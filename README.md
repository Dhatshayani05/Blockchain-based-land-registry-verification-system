# Blockchain-Based Land Registry Verification System

## Overview

This application is a Blockchain-Based Land Registry Verification System designed to improve the security, transparency, and authenticity of land ownership verification. The system integrates Blockchain technology, Artificial Intelligence, OCR-based document analysis, and IPFS storage to detect forged land documents and validate ownership records securely.

The project aims to reduce land fraud, ownership disputes, and document tampering by providing a decentralized and intelligent land verification mechanism.

The application is built using Flask for backend services, React for the frontend interface, and Blockchain smart contracts for secure verification.

![Forgery Detection](./ForgeryDetection.jpeg)
---

## Features

- **Blockchain-Based Verification**: Stores land verification records securely using Blockchain.
- **AI-Powered Forgery Detection**: Detects forged or manipulated land documents using deep learning models.
- **OCR-Based Text Extraction**: Extracts document information automatically from uploaded files.
- **IPFS Integration**: Stores documents securely using decentralized IPFS storage.
- **Smart Contract Validation**: Uses Solidity smart contracts for ownership verification.
- **Document Logic Validation**: Checks consistency and correctness of uploaded documents.
- **Interactive Frontend Interface**: Provides an easy-to-use web interface for users.
- **Automated Verification Workflow**: Combines AI analysis and blockchain validation for secure processing.

---

## Prerequisites

- Python 3.x
- Node.js
- Ganache
- Truffle

### Required Libraries

- `Flask`
- `OpenCV`
- `Pandas`
- `NumPy`
- `TensorFlow`
- `OCR`
- `Web3`
- `IPFS`

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/Dhatshayani05/Blockchain-based-land-registry-verification-system.git
cd Blockchain-based-land-registry-verification-system
```

---

## Backend Setup

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Mac/Linux

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Flask Backend

```bash
python app.py
```

---

## Frontend Setup

```bash
cd frontend
npm install
npm start
```

---

## Blockchain Setup

### Install Truffle

```bash
npm install -g truffle
```

### Compile Smart Contracts

```bash
truffle compile
```

### Deploy Contracts

```bash
truffle migrate
```

---

## Usage

### Start the System

1. Run the Flask backend.
2. Start the React frontend.
3. Deploy Blockchain smart contracts.
4. Upload land-related documents through the web interface.

### Verification Workflow

The system performs:

- OCR-based text extraction
- AI-based forgery detection
- Logic consistency validation
- Blockchain ownership verification
- IPFS-based document storage

The final verification result is displayed to the user through the web interface.

---

## System Modules

- **Frontend Module**: User interaction and document upload.
- **AI Verification Module**: Detects forged and manipulated documents.
- **OCR Module**: Extracts textual information from uploaded files.
- **Blockchain Module**: Stores immutable verification records.
- **IPFS Module**: Handles decentralized document storage.
- **Logic Validator**: Validates consistency and correctness of document details.

---

## Files

- **backend/app.py**: Main Flask backend server.
- **backend/ocr_service.py**: OCR extraction service.
- **backend/ai_service.py**: AI-based document verification.
- **backend/blockchain_service.py**: Blockchain interaction service.
- **backend/ipfs_service.py**: IPFS storage integration.
- **backend/logic_validator.py**: Document validation logic.
- **blockchain/contracts/Land.sol**: Smart contract for land verification.
- **frontend/**: React frontend interface.
- **ai_verification/**: AI model training and preprocessing modules.

---

## Research Contribution

This project combines:

- Blockchain Technology
- Artificial Intelligence
- OCR-Based Verification
- Smart Contracts
- Decentralized Storage

The integration of AI-powered verification with Blockchain immutability improves the reliability and security of land ownership validation systems.

---

## Future Enhancements

- Government database integration
- Multi-user authentication
- Advanced NLP-based document verification
- BiLSTM-based text consistency analysis
- GIS and map-based land visualization
- Real-time blockchain synchronization

---

## Author

Dhatshayani Natarajan

---

## License

This project is developed for academic and research purposes.
