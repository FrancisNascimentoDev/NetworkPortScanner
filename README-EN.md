# 🛡️ NetworkPortScanner
### Asynchronous High-Performance Port Scanner (Python)

---

## 🎯 Project Overview

NetworkPortScanner is a desktop network analysis tool designed to demonstrate advanced Python concurrency and networking concepts.

It integrates:

- AsyncIO event loop management
- Concurrency throttling via Semaphore
- Thread-safe GUI execution
- TCP and UDP socket scanning
- Automated PDF reporting with charts

---

## 🧠 Technical Capabilities Demonstrated

### Advanced Python
- Coroutine orchestration
- AsyncIO task scheduling
- Concurrency control
- Thread + Async integration

### Networking
- TCP port scanning
- UDP probing
- Timeout handling
- Service detection via socket resolution

### Engineering Design
- Non-blocking UI
- Structured reporting system
- Data visualization pipeline
- Clean architecture

---

## ⚙ Architecture

Tkinter GUI  
↓  
Thread Layer  
↓  
AsyncIO Event Loop  
↓  
Socket Communication  
↓  
Data Aggregation  
↓  
PDF + Chart Generation  

---

## 🚀 Features

- Full port range scanning (1–65535)
- Multi-port input support
- TCP / UDP / Both modes
- Turbo mode (1500 concurrent tasks)
- Real-time progress tracking
- Executive-style PDF output

---

## 🛠 Installation

```bash
git clone https://github.com/YOUR_USERNAME/NetworkPortScanner.git
cd NetworkPortScanner
pip install reportlab matplotlib
python main.py
```

## 🔐 Ethical Notice

This tool is intended for:

Educational purposes

Security training

Authorized penetration testing

Network diagnostics