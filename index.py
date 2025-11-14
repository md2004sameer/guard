"""
Simple entry helper for the fraud-demo project.

Usage:
  python index.py train   # generate synthetic data, train and save model
  python index.py serve   # start the Flask API (after training)

This file is intentionally minimal — see train.py and app.py for the real logic.
"""

import sys
import subprocess


def main():
	if len(sys.argv) < 2:
		print("Usage: python index.py [train|serve]")
		return
	cmd = sys.argv[1]
	if cmd == "train":
		subprocess.check_call([sys.executable, "train.py"])
	elif cmd == "serve":
		subprocess.check_call([sys.executable, "app.py"])
	else:
		print("Unknown command:", cmd)


if __name__ == "__main__":
	main()
