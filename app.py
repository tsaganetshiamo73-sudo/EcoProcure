# app.py
"""
pip install streamlit web3 streamlit-js-eval
Run with: streamlit run app.py
"""

import streamlit as st
import json
import time
from web3 import Web3
from streamlit_js_eval import streamlit_js_eval

# Import all configuration values
from config import (
    CONTRACT_ADDRESS, CONTRACT_ABI, SEPOLIA_RPC_URL, SEPOLIA_CHAIN_ID,
    APP_NAME, APP_TAGLINE, APP_DESCRIPTION, LOGO_PATH,
    FARMER_STATUS, REQUEST_STATUS, BATCH_STATUS,
    FARMER_STATUS_COLORS, REQUEST_STATUS_COLORS, BATCH_STATUS_COLORS,
    USER_ROLES
)

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Web3 connection (read-only, no wallet needed for this part)
w3 = Web3(Web3.HTTPProvider(SEPOLIA_RPC_URL))

# CRITICAL FIX: Ensure contract address is checksummed at initialization
try:
    CHECKSUM_CONTRACT_ADDRESS = w3.to_checksum_address(CONTRACT_ADDRESS)
except Exception:
    CHECKSUM_CONTRACT_ADDRESS = CONTRACT_ADDRESS

contract = w3.eth.contract(address=CHECKSUM_CONTRACT_ADDRESS, abi=CONTRACT_ABI)

# =============================================================================
# SESSION STATE INITIALIZATION - FIXED PATTERN
# =============================================================================

# Initialize ALL session state variables safely using proper pattern [^15^]
def init_session_state():
    """Initialize all session state variables safely."""
    if 'wallet_address' not in st.session_state:
        st.session_state.wallet_address = None
    if 'checksum_address' not in st.session_state:
        st.session_state.checksum_address = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'connection_error' not in st.session_state:
        st.session_state.connection_error = None
    if 'pending_tx' not in st.session_state:
        st.session_state.pending_tx = None

# Call initialization immediately
init_session_state()

# =============================================================================
# HEADER SECTION (Logo or Title)
# =============================================================================

# Try to show logo, fall back to title if file missing
try:
    st.image(LOGO_PATH, width=200)
except Exception:
    # Silently fall back to title if logo not found
    st.title(f"🌱 {APP_NAME}")

# Always show tagline and description below
st.caption(f"**{APP_TAGLINE}**")
st.write(APP_DESCRIPTION)

# =============================================================================
# WALLET CONNECTION & NETWORK CHECK
# =============================================================================

def check_wallet_connection():
    """Check if MetaMask is connected and on correct network."""
    # Query accounts quietly (no popup)
    accounts = streamlit_js_eval(
        js_expressions="""
            (async () => {
                if (window.ethereum) {
                    try {
                        const accounts = await window.ethereum.request({ method: 'eth_accounts' });
                        return accounts;
                    } catch (e) {
                        return { error: e.message };
                    }
                }
                return { error: "MetaMask not detected" };
            })()
        """,
        key="check_accounts"
    )

    # Handle error cases properly
    if accounts is None:
        return []
    if isinstance(accounts, dict) and 'error' in accounts:
        return []
    return accounts if accounts else []

def get_chain_id():
    """Get current network chain ID."""
    chain_id = streamlit_js_eval(
        js_expressions="""
            (async () => {
                if (window.ethereum) {
                    try {
                        const chainId = await window.ethereum.request({ method: 'eth_chainId' });
                        return parseInt(chainId, 16);
                    } catch (e) {
                        return null;
                    }
                }
                return null;
            })()
        """,
        key="check_chain"
    )
    return chain_id

# Sidebar wallet section
with st.sidebar:
    st.header("🔐 Wallet Connection")

    # Check current status
    accounts = check_wallet_connection()
    chain_id = get_chain_id()

    if accounts and len(accounts) > 0:
        # CRITICAL FIX: Immediately checksum the address from MetaMask
        raw_address = accounts[0]
        try:
            checksum_addr = w3.to_checksum_address(raw_address)
            st.session_state.wallet_address = raw_address
            st.session_state.checksum_address = checksum_addr
            st.success(f"Connected: {checksum_addr[:6]}...{checksum_addr[-4:]}")
        except Exception as e:
            # Fallback if checksum fails (shouldn't happen with valid addresses)
            st.session_state.wallet_address = raw_address
            st.session_state.checksum_address = raw_address
            st.success(f"Connected: {raw_address[:6]}...{raw_address[-4:]}")

        if chain_id == SEPOLIA_CHAIN_ID:
            st.success("✅ Connected to Sepolia Testnet")
            st.session_state.connection_error = None
        else:
            st.warning("⚠️ Please switch to Sepolia Testnet (Chain ID: 11155111)")
            st.info("How to switch: Open MetaMask → Networks → Sepolia Testnet")
            st.session_state.connection_error = "Wrong network"
    else:
        st.session_state.wallet_address = None
        st.session_state.checksum_address = None
        st.session_state.user_role = None
        st.info("No wallet connected")

        if st.button("Connect MetaMask", key="connect_btn"):
            # Trigger connection popup
            new_accounts = streamlit_js_eval(
                js_expressions="""
                    (async () => {
                        if (window.ethereum) {
                            try {
                                const accounts = await window.ethereum.request({ 
                                    method: 'eth_requestAccounts' 
                                });
                                return accounts;
                            } catch (e) {
                                return { error: e.message };
                            }
                        }
                        return { error: "MetaMask not detected. Please install MetaMask extension." };
                    })()
                """,
                key="connect_click"
            )

            # Handle the result properly
            if new_accounts is None:
                st.error("No response from MetaMask. Please try again.")
            elif isinstance(new_accounts, dict) and 'error' in new_accounts:
                st.error(f"Connection failed: {new_accounts['error']}")
            elif isinstance(new_accounts, list) and len(new_accounts) > 0:
                # CRITICAL FIX: Checksum immediately on connection
                raw_addr = new_accounts[0]
                st.session_state.wallet_address = raw_addr
                try:
                    st.session_state.checksum_address = w3.to_checksum_address(raw_addr)
                except:
                    st.session_state.checksum_address = raw_addr
                st.rerun()
            else:
                st.error("Unexpected response from MetaMask")

    st.divider()

# =============================================================================
# SIDEBAR NAVIGATION
# =============================================================================

with st.sidebar:
    st.header("📍 Navigation")

    # Organize into logical groups based on contract functionality
    page = st.radio(
        "Select a section:",
        [
            "📊 Overview Dashboard",
            "👨‍🌾 Farmer & Supplier Network",
            "📦 Product Batches", 
            "🚚 Transport & Emissions",
            "🧾 Procurement Requests",
            "⚙️ Admin Controls"
        ]
    )

# Check if write operations should be allowed
wallet_connected = st.session_state.wallet_address is not None
correct_network = chain_id == SEPOLIA_CHAIN_ID if chain_id else False
can_write = wallet_connected and correct_network

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def safe_checksum_address(address):
    """Safely convert address to checksum format."""
    if not address:
        return None
    try:
        return w3.to_checksum_address(address)
    except:
        return address

def build_transaction_dict(function_name, args, from_address):
    """Build unsigned transaction dictionary for MetaMask signing."""
    # Get the contract function
    func = getattr(contract.functions, function_name)(*args)

    # CRITICAL FIX: Ensure from address is checksummed
    checksum_from = safe_checksum_address(from_address)
    if not checksum_from:
        raise ValueError("Invalid from_address provided")

    # Estimate gas (with buffer)
    try:
        gas_estimate = func.estimate_gas({'from': checksum_from})
        gas = int(gas_estimate * 1.2)  # 20% buffer
    except Exception as e:
        gas = 300000  # Default fallback

    # Get nonce (transaction count)
    try:
        nonce = w3.eth.get_transaction_count(checksum_from, 'pending')
    except:
        nonce = 0

    # Build transaction dict with ALL addresses checksummed
    tx_dict = {
        'from': checksum_from,
        'to': CHECKSUM_CONTRACT_ADDRESS,
        'data': func._encode_transaction_data(),
        'value': '0x0',
        'gas': hex(gas),
        'gasPrice': hex(w3.to_wei('2', 'gwei')),
        'nonce': hex(nonce),
        'chainId': hex(SEPOLIA_CHAIN_ID)
    }

    return tx_dict

def send_transaction_via_metamask(function_name, args, key_suffix):
    """Send transaction through MetaMask browser extension."""
    if not can_write:
        st.error("Please connect MetaMask and switch to Sepolia Testnet")
        return None

    try:
        # CRITICAL FIX: Use the checksum address if available
        from_addr = st.session_state.get('checksum_address') or st.session_state.wallet_address

        if not from_addr:
            st.error("Wallet address not found. Please reconnect.")
            return None

        # Build transaction with checksummed addresses
        tx_dict = build_transaction_dict(function_name, args, from_addr)

        # Convert to JSON for JS
        tx_json = json.dumps(tx_dict)

        # Send via MetaMask
        result = streamlit_js_eval(
            js_expressions=f"""
                (async () => {{
                    try {{
                        const txHash = await window.ethereum.request({{
                            method: 'eth_sendTransaction',
                            params: [{tx_json}]
                        }});
                        return {{ success: true, hash: txHash }};
                    }} catch (e) {{
                        return {{ success: false, error: e.message }};
                    }}
                }})()
            """,
            key=f"send_tx_{function_name}_{key_suffix}"
        )

        if result is None:
            st.error("No response from MetaMask. Transaction may have been rejected.")
            return None

        if isinstance(result, dict):
            if result.get('success'):
                tx_hash = result['hash']
                st.success("Transaction submitted successfully!")
                st.markdown(f"[View on Sepolia Etherscan](https://sepolia.etherscan.io/tx/{tx_hash})")
                st.session_state.pending_tx = tx_hash
                return tx_hash
            else:
                error_msg = result.get('error', 'Unknown error')
                if 'user rejected' in error_msg.lower():
                    st.warning("Transaction was rejected by user.")
                else:
                    st.error(f"Transaction failed: {error_msg}")
        else:
            st.error("Unexpected response from MetaMask")

        return None

    except Exception as e:
        st.error(f"Error preparing transaction: {str(e)}")
        return None

def get_user_role(address):
    """Determine user role based on their status in the contract."""
    if not address:
        return None

    try:
        checksum_addr = safe_checksum_address(address)
        farmer_data = contract.functions.farmers(checksum_addr).call()

        if farmer_data[0] == "0x0000000000000000000000000000000000000000":
            return "buyer"  # Default role for non-registered users

        status = farmer_data[2]
        if status in [1, 2]:  # Verified or Active
            # Check if they have created batches to determine if they're a supplier
            return "supplier"
        return "farmer"
    except Exception:
        return "buyer"

def check_is_admin(address):
    """Check if the given address is the contract admin."""
    if not address:
        return False

    try:
        current_admin = contract.functions.admin().call()
        checksum_admin = safe_checksum_address(current_admin)
        checksum_user = safe_checksum_address(address)
        return checksum_user and checksum_admin and checksum_user.lower() == checksum_admin.lower()
    except Exception:
        return False

def get_status_color(status_code, status_type):
    """Return appropriate color for status code."""
    if status_type == "farmer":
        return FARMER_STATUS_COLORS.get(status_code, "gray")
    elif status_type == "request":
        return REQUEST_STATUS_COLORS.get(status_code, "gray")
    elif status_type == "batch":
        return BATCH_STATUS_COLORS.get(status_code, "gray")
    return "gray"

def display_farmer_status(status_code):
    """Display farmer/supplier status with appropriate color."""
    status_text = FARMER_STATUS.get(status_code, "Unknown")
    color = get_status_color(status_code, "farmer")
    st.markdown(f"<span style='color: {color}; font-weight: bold;'>● {status_text}</span>", unsafe_allow_html=True)

def display_request_status(status_code):
    """Display request status with appropriate color."""
    status_text = REQUEST_STATUS.get(status_code, "Unknown")
    color = get_status_color(status_code, "request")
    st.markdown(f"<span style='color: {color}; font-weight: bold;'>● {status_text}</span>", unsafe_allow_html=True)

def display_batch_status(status_code):
    """Display batch status with appropriate color."""
    status_text = BATCH_STATUS.get(status_code, "Unknown")
    color = get_status_color(status_code, "batch")
    st.markdown(f"<span style='color: {color}; font-weight: bold;'>● {status_text}</span>", unsafe_allow_html=True)

# =============================================================================
# PAGE: OVERVIEW DASHBOARD
# =============================================================================

if page == "📊 Overview Dashboard":
    st.header("Dashboard Overview")
    st.write("Real-time view of the EcoProcure network status.")

    # Create columns for key metrics
    col1, col2, col3, col4 = st.columns(4)

    with st.spinner("Fetching network statistics..."):
        try:
            # Total batches created
            batch_count = contract.functions.batchCounter().call()
            col1.metric("Total Product Batches", batch_count)

            # Total procurement requests
            request_count = contract.functions.requestCounter().call()
            col2.metric("Total Procurement Requests", request_count)

            # Contract admin
            admin_addr = contract.functions.admin().call()
            col3.metric("Network Administrator", f"{admin_addr[:6]}...{admin_addr[-4:]}")

            # Connection status
            if wallet_connected:
                col4.metric("Your Wallet", "Connected", delta="Active")
            else:
                col4.metric("Your Wallet", "Not Connected", delta="Offline", delta_color="inverse")

        except Exception as e:
            st.error(f"Unable to load dashboard data: {str(e)}")

    st.divider()

    # User Role Info
    if wallet_connected:
        st.subheader("Your Role")
        user_role = get_user_role(st.session_state.wallet_address)
        is_admin = check_is_admin(st.session_state.wallet_address)

        if is_admin:
            role_info = USER_ROLES["admin"]
            st.info(f"{role_info['icon']} **{role_info['display_name']}** - {role_info['description']}")
        elif user_role and user_role in USER_ROLES:
            role_info = USER_ROLES[user_role]
            st.info(f"{role_info['icon']} **{role_info['display_name']}** - {role_info['description']}")
        else:
            st.info("🛒 **Buyer** - You can create procurement requests")

    st.divider()

    # Quick Actions Section
    st.subheader("Quick Actions")

    quick_col1, quick_col2, quick_col3 = st.columns(3)

    with quick_col1:
        st.info("👨‍🌾 **Join as Farmer/Supplier**\n\nApply to become a verified supplier in the network.")

    with quick_col2:
        st.info("📦 **Track a Batch**\n\nView the journey of any product batch.")
        lookup_batch = st.number_input("Enter Batch ID", min_value=1, step=1, key="dash_batch_lookup")
        if st.button("View Batch"):
            st.session_state.lookup_batch_id = lookup_batch

    with quick_col3:
        st.info("🧾 **Create Request**\n\nStart a new procurement request.")

# =============================================================================
# PAGE: FARMER & SUPPLIER NETWORK
# =============================================================================

elif page == "👨‍🌾 Farmer & Supplier Network":
    st.header("Farmer & Supplier Network")
    st.write("Manage supplier registrations and verification status.")

    tab1, tab2 = st.tabs(["🔍 Lookup Participant", "➕ Register / Manage"])

    # Tab 1: Lookup
    with tab1:
        st.subheader("Find Farmer or Supplier Details")
        lookup_address = st.text_input(
            "Enter Wallet Address", 
            placeholder="0x...",
            help="Enter the Ethereum address of the farmer or supplier (42 characters starting with 0x)"
        )

        if st.button("Search"):
            if lookup_address and len(lookup_address) == 42 and lookup_address.startswith("0x"):
                with st.spinner("Fetching participant data..."):
                    try:
                        # Convert to checksum address for safety
                        checksum_addr = safe_checksum_address(lookup_address)
                        farmer_data = contract.functions.farmers(checksum_addr).call()

                        if farmer_data[0] == "0x0000000000000000000000000000000000000000":
                            st.warning("No farmer or supplier found at this address.")
                        else:
                            st.success("Participant found!")

                            col1, col2 = st.columns(2)
                            with col1:
                                st.write("**Name/Organization:**")
                                st.info(farmer_data[1])

                                st.write("**Wallet Address:**")
                                st.code(farmer_data[0])

                            with col2:
                                st.write("**Current Status:**")
                                display_farmer_status(farmer_data[2])

                                st.write("**Sustainability Info:**")
                                st.info(farmer_data[3] if farmer_data[3] else "No data provided")

                    except Exception as e:
                        st.error(f"Error loading data: {str(e)}")
            else:
                st.error("Please enter a valid Ethereum address (42 characters starting with 0x)")

    # Tab 2: Register and Manage
    with tab2:
        st.subheader("Apply as Farmer or Supplier")

        if not can_write:
            st.warning("Connect MetaMask to apply or perform admin actions")

        # Role selection
        role_type = st.radio(
            "I want to register as:",
            ["Farmer (Primary Producer)", "Supplier (Aggregator/Distributor)"],
            help="Farmers create initial batches. Suppliers can also create batches and record transport."
        )

        with st.form("apply_farmer_form"):
            org_name = st.text_input("Your Farm/Organization Name", max_chars=100)
            sustainability_data = st.text_area(
                "Sustainability Credentials", 
                placeholder="Describe your sustainable practices, certifications, location, etc.",
                help="This information helps verify your commitment to eco-friendly practices"
            )

            submitted = st.form_submit_button("Submit Application")
            if submitted:
                if not org_name:
                    st.error("Please enter your organization name")
                elif not can_write:
                    st.error("Please connect MetaMask first")
                else:
                    # Both farmers and suppliers use the same contract function
                    send_transaction_via_metamask("applyAsFarmer", [org_name, sustainability_data], "apply")

        st.divider()
        st.subheader("Admin: Verify Participants")

        if wallet_connected:
            is_admin = check_is_admin(st.session_state.wallet_address)

            if is_admin:
                st.success("You are logged in as Administrator")

                verify_address = st.text_input(
                    "Address to Verify", 
                    placeholder="0x...",
                    key="verify_addr"
                )

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Verify Participant"):
                        if verify_address:
                            try:
                                addr = safe_checksum_address(verify_address)
                                send_transaction_via_metamask("verifyFarmer", [addr], "verify")
                            except Exception as e:
                                st.error(f"Invalid address: {str(e)}")
                        else:
                            st.error("Enter an address")

                with col2:
                    status_options = {v: k for k, v in FARMER_STATUS.items()}
                    new_status = st.selectbox("Update Status To:", list(status_options.keys()))
                    if st.button("Update Status"):
                        if verify_address:
                            try:
                                addr = safe_checksum_address(verify_address)
                                status_code = status_options[new_status]
                                send_transaction_via_metamask("updateFarmerStatus", [addr, status_code], "update")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                        else:
                            st.error("Enter an address")
            else:
                st.info("Administrator functions are restricted to the contract owner")

# =============================================================================
# PAGE: PRODUCT BATCHES
# =============================================================================

elif page == "📦 Product Batches":
    st.header("Product Batches")
    st.write("Create and track product batches through the supply chain.")

    tab1, tab2 = st.tabs(["📋 View Batches", "➕ Create & Update"])

    # Tab 1: View
    with tab1:
        st.subheader("Batch Lookup")

        batch_id = st.number_input("Enter Batch ID", min_value=1, step=1, key="batch_lookup")

        if st.button("Load Batch Details"):
            with st.spinner("Fetching batch information..."):
                try:
                    batch_data = contract.functions.batches(int(batch_id)).call()

                    if batch_data[0] == 0:
                        st.warning("Batch not found.")
                    else:
                        col1, col2, col3 = st.columns(3)

                        with col1:
                            st.metric("Batch ID", batch_data[0])
                            st.write("**Producer:**")
                            st.code(batch_data[1])

                        with col2:
                            st.write("**Current Stage:**")
                            display_batch_status(batch_data[2])

                        with col3:
                            st.write("**Product Details:**")
                            st.info(batch_data[3] if batch_data[3] else "No additional data")

                        # Check for transport data
                        transport_data = contract.functions.transports(int(batch_id)).call()
                        if transport_data[0] != 0:  # batchId field is non-zero
                            st.divider()
                            st.subheader("🚚 Associated Transport Record")
                            t_col1, t_col2, t_col3 = st.columns(3)
                            t_col1.metric("Distance (km)", transport_data[1])
                            t_col2.metric("Fuel Used (liters)", f"{transport_data[2]/100:.2f}")
                            t_col3.metric("CO2 Emissions (kg)", f"{transport_data[3]/100:.2f}")

                except Exception as e:
                    st.error(f"Error loading batch: {str(e)}")

        # Show recent batches
        st.divider()
        st.subheader("Recent Batches")
        try:
            total_batches = contract.functions.batchCounter().call()
            if total_batches > 0:
                # Show last 5 batches or fewer
                start = max(1, total_batches - 4)
                recent_batches = []
                for i in range(start, total_batches + 1):
                    try:
                        batch = contract.functions.batches(i).call()
                        recent_batches.append({
                            "ID": batch[0],
                            "Producer": f"{batch[1][:6]}...{batch[1][-4:]}",
                            "Status": BATCH_STATUS.get(batch[2], "Unknown")
                        })
                    except:
                        continue

                if recent_batches:
                    st.table(recent_batches)
            else:
                st.info("No batches created yet")
        except Exception as e:
            st.error(f"Could not load recent batches: {str(e)}")

    # Tab 2: Create and Update
    with tab2:
        st.subheader("Create New Batch")

        if not can_write:
            st.warning("Connect MetaMask to create batches")

        # Check user permissions
        can_create = False
        if wallet_connected:
            user_role = get_user_role(st.session_state.wallet_address)
            is_admin = check_is_admin(st.session_state.wallet_address)
            role_info = USER_ROLES.get(user_role, {})
            can_create = role_info.get('can_create_batch', False) or is_admin

        if wallet_connected and not can_create:
            st.warning("You must be a verified Farmer or Supplier to create batches")

        with st.form("create_batch_form"):
            batch_data = st.text_area(
                "Batch Details", 
                placeholder="Enter product type, quantity, harvest date, origin, etc.",
                help="This data is stored permanently on the blockchain"
            )

            create_submitted = st.form_submit_button("Create Batch")
            if create_submitted:
                if not can_write:
                    st.error("Please connect MetaMask")
                elif not can_create:
                    st.error("You must be a verified Farmer or Supplier to create batches")
                else:
                    send_transaction_via_metamask("createBatch", [batch_data], "create")

        st.divider()
        st.subheader("Update Batch Status")

        update_batch_id = st.number_input("Batch ID to Update", min_value=1, step=1, key="update_batch")

        status_options = {v: k for k, v in BATCH_STATUS.items()}
        new_batch_status = st.selectbox("New Status:", list(status_options.keys()))

        if st.button("Update Status"):
            if not can_write:
                st.error("Connect MetaMask first")
            else:
                try:
                    status_code = status_options[new_batch_status]
                    send_transaction_via_metamask("updateBatchStatus", [int(update_batch_id), status_code], "update")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# =============================================================================
# PAGE: TRANSPORT & EMISSIONS
# =============================================================================

elif page == "🚚 Transport & Emissions":
    st.header("Transport & Emissions Tracking")
    st.write("Record and calculate the environmental impact of product transportation.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🧮 Emissions Calculator")
        st.write("Calculate CO2 emissions before recording transport.")

        calc_fuel = st.number_input("Fuel Amount (liters)", min_value=0.0, step=0.1, key="calc_fuel")

        if st.button("Calculate Emissions"):
            with st.spinner("Calculating..."):
                try:
                    # Use pure function (no gas needed)
                    emissions = contract.functions.calculateEmissions(int(calc_fuel * 100)).call()
                    st.success(f"Estimated CO2 Emissions: {emissions/100:.2f} kg")
                    st.info("Calculation: 1 liter diesel ≈ 2.68 kg CO2")
                except Exception as e:
                    st.error(f"Calculation error: {str(e)}")

    with col2:
        st.subheader("📝 Record Transport")

        if not can_write:
            st.warning("Connect MetaMask to record transport data")

        # Check permissions
        can_record = False
        if wallet_connected:
            user_role = get_user_role(st.session_state.wallet_address)
            is_admin = check_is_admin(st.session_state.wallet_address)
            role_info = USER_ROLES.get(user_role, {})
            can_record = role_info.get('can_record_transport', False) or is_admin

        if wallet_connected and not can_record:
            st.info("Only Suppliers and Transporters can record transport data")

        with st.form("transport_form"):
            transport_batch_id = st.number_input(
                "Batch ID", 
                min_value=1, 
                step=1,
                help="The batch being transported"
            )
            distance = st.number_input(
                "Distance (kilometers)", 
                min_value=0, 
                step=1,
                help="Total transport distance"
            )
            fuel_used = st.number_input(
                "Fuel Used (liters)", 
                min_value=0.0, 
                step=0.1,
                help="Amount of fuel consumed"
            )

            record_submitted = st.form_submit_button("Record Transport")
            if record_submitted:
                if not can_write:
                    st.error("Please connect MetaMask")
                elif not can_record:
                    st.error("You don't have permission to record transport")
                else:
                    # Convert fuel to integer (contract expects uint)
                    fuel_int = int(fuel_used * 100)  # Multiply by 100 to handle 2 decimal places
                    send_transaction_via_metamask(
                        "recordTransport", 
                        [int(transport_batch_id), int(distance), fuel_int], 
                        "record"
                    )

    st.divider()
    st.subheader("📊 View Transport Records")

    view_batch_id = st.number_input("Enter Batch ID to view transport", min_value=1, step=1, key="view_transport")

    if st.button("View Transport Details"):
        with st.spinner("Loading transport data..."):
            try:
                transport = contract.functions.transports(int(view_batch_id)).call()

                if transport[0] == 0:
                    st.warning("No transport record found for this batch.")
                else:
                    t_col1, t_col2, t_col3 = st.columns(3)
                    t_col1.metric("Batch ID", transport[0])
                    t_col2.metric("Distance", f"{transport[1]} km")
                    t_col3.metric("Fuel Used", f"{transport[2]/100:.2f} liters")

                    st.success(f"**Total CO2 Emissions:** {transport[3]/100:.2f} kg")

            except Exception as e:
                st.error(f"Error loading transport data: {str(e)}")

# =============================================================================
# PAGE: PROCUREMENT REQUESTS
# =============================================================================

elif page == "🧾 Procurement Requests":
    st.header("Procurement Requests")
    st.write("Manage purchase requests from request creation to final closure.")

    tab1, tab2 = st.tabs(["📋 View Requests", "⚡ Actions"])

    with tab1:
        st.subheader("Request Lookup")

        req_id = st.number_input("Enter Request ID", min_value=1, step=1, key="req_lookup")

        if st.button("Load Request"):
            with st.spinner("Fetching request details..."):
                try:
                    req_data = contract.functions.requests(int(req_id)).call()

                    if req_data[0] == 0:
                        st.warning("Request not found.")
                    else:
                        r_col1, r_col2, r_col3 = st.columns(3)

                        with r_col1:
                            st.metric("Request ID", req_data[0])
                            st.write("**Requester:**")
                            st.code(req_data[2])

                        with r_col2:
                            st.write("**Status:**")
                            display_request_status(req_data[3])
                            st.write("**Linked Batch:**")
                            st.info(f"Batch #{req_data[1]}")

                        with r_col3:
                            if req_data[4] > 0:  # Has emissions data
                                st.metric("Total Emissions", f"{req_data[4]/100:.2f} kg CO2")
                            else:
                                st.info("Emissions not yet calculated")

                except Exception as e:
                    st.error(f"Error loading request: {str(e)}")

        # List recent requests
        st.divider()
        st.subheader("Recent Requests")
        try:
            total_reqs = contract.functions.requestCounter().call()
            if total_reqs > 0:
                start = max(1, total_reqs - 4)
                recent_reqs = []
                for i in range(start, total_reqs + 1):
                    try:
                        req = contract.functions.requests(i).call()
                        recent_reqs.append({
                            "ID": req[0],
                            "Batch": req[1],
                            "Requester": f"{req[2][:6]}...{req[2][-4:]}",
                            "Status": REQUEST_STATUS.get(req[3], "Unknown")
                        })
                    except:
                        continue

                if recent_reqs:
                    st.table(recent_reqs)
            else:
                st.info("No requests created yet")
        except Exception as e:
            st.error(f"Could not load recent requests: {str(e)}")

    with tab2:
        st.subheader("Create New Request")

        if not can_write:
            st.warning("Connect MetaMask to create or manage requests")

        # Check permissions
        can_request = True  # Buyers, farmers, suppliers can all create requests

        with st.form("create_request_form"):
            request_batch_id = st.number_input(
                "Batch ID to Request", 
                min_value=1, 
                step=1,
                help="Enter the ID of the batch you want to procure"
            )

            create_req_submitted = st.form_submit_button("Create Request")
            if create_req_submitted:
                if not can_write:
                    st.error("Please connect MetaMask")
                elif not can_request:
                    st.error("You don't have permission to create requests")
                else:
                    send_transaction_via_metamask("createRequest", [int(request_batch_id)], "create")

        st.divider()
        st.subheader("Admin: Manage Request Lifecycle")

        if wallet_connected:
            is_admin = check_is_admin(st.session_state.wallet_address)

            if is_admin:
                manage_req_id = st.number_input("Request ID to Manage", min_value=1, step=1, key="manage_req")

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("✅ Approve Request"):
                        send_transaction_via_metamask("approveRequest", [int(manage_req_id)], "approve")

                    if st.button("❌ Reject Request"):
                        send_transaction_via_metamask("rejectRequest", [int(manage_req_id)], "reject")

                with col2:
                    if st.button("📦 Start Fulfillment"):
                        send_transaction_via_metamask("startFulfillment", [int(manage_req_id)], "start")

                    if st.button("✔️ Close Request"):
                        send_transaction_via_metamask("closeRequest", [int(manage_req_id)], "close")

                # Fulfill is special - can be done by anyone (transporter) when status is PendingFulfillment
                if st.button("🚚 Mark as Fulfilled"):
                    send_transaction_via_metamask("fulfillRequest", [int(manage_req_id)], "fulfill")

            else:
                st.info("Only the administrator can approve, reject, or close requests")
                st.info("However, anyone can mark a request as fulfilled when it's in the delivery stage")

# =============================================================================
# PAGE: ADMIN CONTROLS
# =============================================================================

elif page == "⚙️ Admin Controls":
    st.header("Administrator Controls")
    st.write("Contract administration and system overview.")

    if wallet_connected:
        is_admin = check_is_admin(st.session_state.wallet_address)
        current_admin = contract.functions.admin().call()

        st.info(f"Current Admin Address: `{current_admin}`")
        st.info(f"Your Address: `{st.session_state.wallet_address}`")

        if is_admin:
            st.success("✅ You are the administrator")

            st.divider()
            st.subheader("System Statistics")

            try:
                stats_col1, stats_col2 = st.columns(2)

                with stats_col1:
                    st.metric("Contract Address", f"{CHECKSUM_CONTRACT_ADDRESS[:6]}...{CHECKSUM_CONTRACT_ADDRESS[-4:]}")
                    st.code(CHECKSUM_CONTRACT_ADDRESS)

                with stats_col2:
                    st.metric("Network", "Sepolia Testnet")
                    st.write(f"Chain ID: {SEPOLIA_CHAIN_ID}")

            except Exception as e:
                st.error(f"Error loading stats: {str(e)}")

            st.divider()
            st.subheader("Role Management")
            st.write("Available roles in the system:")

            for role_key, role_info in USER_ROLES.items():
                with st.expander(f"{role_info['icon']} {role_info['display_name']}"):
                    st.write(f"**Description:** {role_info['description']}")
                    st.write(f"**Permissions:**")
                    st.write(f"- Can create batches: {'Yes' if role_info.get('can_create_batch') else 'No'}")
                    st.write(f"- Can record transport: {'Yes' if role_info.get('can_record_transport') else 'No'}")
                    st.write(f"- Can create requests: {'Yes' if role_info.get('can_create_request') else 'No'}")
                    st.write(f"- Needs verification: {'Yes' if role_info.get('needs_verification') else 'No'}")
        else:
            st.warning("You are not the administrator. These controls are restricted.")
    else:
        st.error("Please connect MetaMask to verify administrator status")

# =============================================================================
# FOOTER
# =============================================================================

st.divider()
st.caption(f"{APP_NAME} • Built on Sepolia Testnet • Contract: {CHECKSUM_CONTRACT_ADDRESS[:6]}...{CHECKSUM_CONTRACT_ADDRESS[-4:]}")
