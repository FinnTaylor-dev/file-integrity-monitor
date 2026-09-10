# File Integrity Monitoring (FIM) tool

A python based tool to detect unauthorised file changes, deletions or modifications in real time.
FIM are used to detect unauthorized changes to critical files and system configurations, helping to identify potential security breaches and ensuring compliance with regulations. They continuously monitor and alert on modifications, providing a layer of protection against cyberattacks.

View the whole writeup [here](https://pinxi.envs.net/projects/fim/)

## Features
- Real time monitoring of specified directories with subdirectory support.
- SHA-256 hashing for file integrity checks.
- Logging and alerting for unauthorised changes.
- Configurable via `config.py`.
- Support for [ntfy.sh](https://ntfy.sh)

![ntfy](screenshot/ntfy.png)


## Installation
1. Clone the repo:
```bash
git clone https://github.com/FinnTaylor-dev/file-integrity-monitor.git 
cd file-integrity-monitor
```
2. Install dependencies
```bash
pip3 install -r requirements.txt
```

## Technologies
+ Python
+ Watchdog - for monitoring
+ hashlib - for file hashing

## How it works
1. Scans files inside `tests`
2. Generates SHA-256 hashes
3. Stores baseline hashesh in `data/baseline.json`
4. Compares hashes every second.
5. Detects
    + modified files
    + new files
    + deleted files
    + new directories
6. stores logs inside `data/log.txt`
7. Alerts via `ntf.sh` and/or command line.

## Usage

Configure files inside of `config.py`
```bash
python3 monitor.py
```


