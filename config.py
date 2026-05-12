# config.py
"""
This configuration file stores all the settings and constants for the EcoProcure 
Streamlit application. Think of it as the "settings" page where we keep important 
addresses, connection details, and translations between technical codes and 
human-readable labels.

Sections:
1. CONTRACT_CONFIG: Blockchain connection details and the contract's programming interface (ABI)
2. APP_METADATA: Display text shown throughout the user interface
3. STATUS_MAPPINGS: Dictionaries that translate numeric status codes into plain English
4. ROLE_CONFIG: User role definitions and permissions
"""

# =============================================================================
# 1. CONTRACT CONFIGURATION
# =============================================================================

CONTRACT_ADDRESS = "0xA02C2876459e29312A231c45d15845384ee907c8"
SEPOLIA_RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
SEPOLIA_CHAIN_ID = 11155111

CONTRACT_ABI = [
    # State Variables (View Functions)
    {
        "inputs": [],
        "name": "admin",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "", "type": "address"}],
        "name": "farmers",
        "outputs": [
            {"internalType": "address", "name": "id", "type": "address"},
            {"internalType": "string", "name": "name", "type": "string"},
            {"internalType": "enum EcoProcure.FarmerStatus", "name": "status", "type": "uint8"},
            {"internalType": "string", "name": "sustainabilityData", "type": "string"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "batchCounter",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "name": "batches",
        "outputs": [
            {"internalType": "uint256", "name": "id", "type": "uint256"},
            {"internalType": "address", "name": "farmer", "type": "address"},
            {"internalType": "enum EcoProcure.BatchStatus", "name": "status", "type": "uint8"},
            {"internalType": "string", "name": "data", "type": "string"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "name": "transports",
        "outputs": [
            {"internalType": "uint256", "name": "batchId", "type": "uint256"},
            {"internalType": "uint256", "name": "distance", "type": "uint256"},
            {"internalType": "uint256", "name": "fuelUsed", "type": "uint256"},
            {"internalType": "uint256", "name": "emissions", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "requestCounter",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "name": "requests",
        "outputs": [
            {"internalType": "uint256", "name": "id", "type": "uint256"},
            {"internalType": "uint256", "name": "batchId", "type": "uint256"},
            {"internalType": "address", "name": "requester", "type": "address"},
            {"internalType": "enum EcoProcure.RequestStatus", "name": "status", "type": "uint8"},
            {"internalType": "uint256", "name": "totalEmissions", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    # Farmer Functions
    {
        "inputs": [{"internalType": "string", "name": "_name", "type": "string"}, {"internalType": "string", "name": "_data", "type": "string"}],
        "name": "applyAsFarmer",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "_farmer", "type": "address"}],
        "name": "verifyFarmer",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "_farmer", "type": "address"}, {"internalType": "enum EcoProcure.FarmerStatus", "name": "_status", "type": "uint8"}],
        "name": "updateFarmerStatus",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    # Batch Functions
    {
        "inputs": [{"internalType": "string", "name": "_data", "type": "string"}],
        "name": "createBatch",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_batchId", "type": "uint256"}, {"internalType": "enum EcoProcure.BatchStatus", "name": "_status", "type": "uint8"}],
        "name": "updateBatchStatus",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    # Transport Functions
    {
        "inputs": [{"internalType": "uint256", "name": "fuelUsed", "type": "uint256"}],
        "name": "calculateEmissions",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "pure",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_batchId", "type": "uint256"}, {"internalType": "uint256", "name": "_distance", "type": "uint256"}, {"internalType": "uint256", "name": "_fuelUsed", "type": "uint256"}],
        "name": "recordTransport",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    # Request Functions
    {
        "inputs": [{"internalType": "uint256", "name": "_batchId", "type": "uint256"}],
        "name": "createRequest",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_id", "type": "uint256"}],
        "name": "approveRequest",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_id", "type": "uint256"}],
        "name": "rejectRequest",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_id", "type": "uint256"}],
        "name": "startFulfillment",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_id", "type": "uint256"}],
        "name": "fulfillRequest",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "_id", "type": "uint256"}],
        "name": "closeRequest",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    # Events
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "address", "name": "farmer", "type": "address"}],
        "name": "FarmerApplied",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "address", "name": "farmer", "type": "address"}],
        "name": "FarmerVerified",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "address", "name": "farmer", "type": "address"}, {"indexed": False, "internalType": "enum EcoProcure.FarmerStatus", "name": "status", "type": "uint8"}],
        "name": "FarmerStatusUpdated",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "batchId", "type": "uint256"}, {"indexed": False, "internalType": "address", "name": "farmer", "type": "address"}],
        "name": "BatchCreated",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "batchId", "type": "uint256"}, {"indexed": False, "internalType": "enum EcoProcure.BatchStatus", "name": "status", "type": "uint8"}],
        "name": "BatchUpdated",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "batchId", "type": "uint256"}, {"indexed": False, "internalType": "uint256", "name": "emissions", "type": "uint256"}],
        "name": "TransportRecorded",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "requestId", "type": "uint256"}],
        "name": "RequestCreated",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "requestId", "type": "uint256"}],
        "name": "RequestApproved",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "requestId", "type": "uint256"}],
        "name": "RequestRejected",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "requestId", "type": "uint256"}],
        "name": "FulfillmentStarted",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "requestId", "type": "uint256"}, {"indexed": False, "internalType": "uint256", "name": "emissions", "type": "uint256"}],
        "name": "RequestFulfilled",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [{"indexed": False, "internalType": "uint256", "name": "requestId", "type": "uint256"}],
        "name": "RequestClosed",
        "type": "event"
    }
]

# =============================================================================
# 2. APPLICATION METADATA
# =============================================================================

APP_NAME = "EcoProcure"
APP_TAGLINE = "Transparent, Sustainable Supply Chain Management"
APP_DESCRIPTION = "A blockchain-based system that tracks product batches from farm to delivery, ensuring sustainability and transparency in every step of procurement."

LOGO_PATH = "logo.png"  # Place logo.png in the same directory, or leave as is to use app name

# =============================================================================
# 3. STATUS MAPPINGS (Human-Readable Translations)
# =============================================================================

# These translate the numeric codes stored in the blockchain into plain English labels
FARMER_STATUS = {
    0: "Applied",
    1: "Verified", 
    2: "Active",
    3: "Suspended",
    4: "Rejected"
}

REQUEST_STATUS = {
    0: "Requested",
    1: "Approved",
    2: "Rejected", 
    3: "Pending Fulfillment",
    4: "Fulfilled",
    5: "Closed"
}

BATCH_STATUS = {
    0: "Harvested",
    1: "Aggregated",
    2: "In Transit",
    3: "Delivered",
    4: "Processed"
}

# Color coding for status display (Streamlit color names or hex)
FARMER_STATUS_COLORS = {
    0: "blue",      # Applied
    1: "green",     # Verified
    2: "green",     # Active  
    3: "orange",    # Suspended
    4: "red"        # Rejected
}

REQUEST_STATUS_COLORS = {
    0: "blue",      # Requested
    1: "green",     # Approved
    2: "red",       # Rejected
    3: "orange",    # Pending Fulfillment
    4: "green",     # Fulfilled
    5: "gray"       # Closed
}

BATCH_STATUS_COLORS = {
    0: "green",     # Harvested
    1: "blue",      # Aggregated
    2: "orange",    # In Transit
    3: "green",     # Delivered
    4: "blue"       # Processed
}

# =============================================================================
# 4. ROLE CONFIGURATION
# =============================================================================

# User roles in the system
USER_ROLES = {
    "farmer": {
        "display_name": "Farmer",
        "description": "Primary producers who create and manage product batches",
        "icon": "👨‍🌾",
        "can_create_batch": True,
        "can_record_transport": False,
        "can_create_request": True,
        "needs_verification": True
    },
    "supplier": {
        "display_name": "Supplier",
        "description": "Verified suppliers who aggregate and distribute products",
        "icon": "🏭",
        "can_create_batch": True,
        "can_record_transport": True,
        "can_create_request": True,
        "needs_verification": True
    },
    "transporter": {
        "display_name": "Transporter",
        "description": "Logistics providers who record transport and emissions data",
        "icon": "🚚",
        "can_create_batch": False,
        "can_record_transport": True,
        "can_create_request": False,
        "needs_verification": False
    },
    "buyer": {
        "display_name": "Buyer",
        "description": "Procurement officers who create and manage purchase requests",
        "icon": "🛒",
        "can_create_batch": False,
        "can_record_transport": False,
        "can_create_request": True,
        "needs_verification": False
    },
    "admin": {
        "display_name": "Administrator",
        "description": "System administrators who verify users and approve requests",
        "icon": "⚙️",
        "can_create_batch": False,
        "can_record_transport": False,
        "can_create_request": False,
        "needs_verification": False,
        "is_admin": True
    }
}
