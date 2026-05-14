import requests

IPFS_API = "http://127.0.0.1:5001/api/v0/add"


def upload_to_ipfs(file_path):
    with open(file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(IPFS_API, files=files)

    if response.status_code != 200:
        raise Exception("IPFS upload failed")

    cid = response.json()["Hash"]

    return {
        "cid": cid,
        "url": f"http://127.0.0.1:9090/ipfs/{cid}"
    }