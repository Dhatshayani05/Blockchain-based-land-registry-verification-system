from web3 import Web3
import json
import hashlib
import os

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
assert w3.is_connected(), "Ganache not connected"

# Contract artifact path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTRACT_PATH = os.path.join(
    BASE_DIR,
    "..",
    "blockchain",
    "client",
    "src",
    "artifacts",
    "Land.json"
)

with open(CONTRACT_PATH) as f:
    contract_json = json.load(f)

contract_abi = contract_json["abi"]
contract_address = contract_json["networks"]["5777"]["address"]

contract = w3.eth.contract(address=contract_address, abi=contract_abi)
account = w3.eth.accounts[0]


# ---------------- HASH ----------------
def generate_hash(file_path):
    with open(file_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ---------------- CONVERT HEX STRING → BYTES32 ----------------
def to_bytes32(hex_hash):
    """
    Convert SHA256 hex string to Solidity bytes32
    """
    return Web3.to_bytes(hexstr=hex_hash)


# ---------------- STORE DOCUMENT ----------------
def store_document_on_blockchain(doc_hash, cid):

    # Convert to bytes32 before sending to contract
    hash_bytes = to_bytes32(doc_hash)

    tx = contract.functions.storeDocument(hash_bytes, cid).transact({
        "from": account
    })

    w3.eth.wait_for_transaction_receipt(tx)


# ---------------- VERIFY DOCUMENT ----------------
def verify_document_on_blockchain(doc_hash):

    # Convert to bytes32 before checking
    hash_bytes = to_bytes32(doc_hash)

    return contract.functions.verifyHash(hash_bytes).call()