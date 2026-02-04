# House_Gard
SE_26 productivity tool

Kotaro Wakui

Noah Kerr

Reed Shields

Nicholas Walker

Dillon Martinez

---

# Git Helper - Setup Guide

## What Is This?

Git Helper is a desktop app with buttons that lets you do common Git/GitHub tasks without using the command line. It walks you through pushing, pulling, cloning, and more.

---

## How to Set Up (Do This Once)

### Step 1: Install Python

You need Python 3 on your computer. Check if you have it:

```
python3 --version
```

If you don't have it, download it from https://www.python.org/downloads/

### Step 2: Clone the Repository

Open Terminal (Mac) or Command Prompt (Windows) and run:

```
git clone https://github.com/swosu/House_Gard.git
```

This downloads the project to your computer.

### Step 3: Go Into the Project Folder

```
cd House_Gard
```

### Step 4: Install the Required Library

```
pip install customtkinter
```

If `pip` doesn't work, try:

```
pip3 install customtkinter
```

### Step 5: (Optional) Install GitHub CLI for GitHub Features

```
brew install gh
```

Then authenticate:

```
gh auth login
```

Follow the prompts and select GitHub.com, HTTPS, and Login with a web browser.

---

## How to Open the App

Every time you want to use the app, open Terminal and run:

```
cd House_Gard
python main.py
```

If `python` doesn't work, try:

```
python3 main.py
```

A window will pop up. That's the app!

---

## How to Use the App

### First Time: Select Your Repository
1. Click **Browse**
2. Navigate to the project folder on your computer
3. Select it

### To Push Your Changes (Save to GitHub)
Click **Push Wizard** (the green button) and follow the steps, OR do it manually:

1. Click **1. Add All** (stages your changed files)
2. Click **2. Commit** (type a message like "fixed bug" or "added feature")
3. Click **3. Push** (uploads to GitHub)

### To Get Latest Code from GitHub
Click **Pull Wizard** (the blue button), OR just click **Pull**

### To Clone a New Repository
1. Click **Clone**
2. Paste the GitHub URL
3. Pick where to save it

### Need Help?
Click the **Help/Guide** button in the top right for detailed instructions on every feature.

---

## Troubleshooting

**"python not found"**
Try `python3` instead of `python`

**"pip not found"**
Try `pip3` instead of `pip`

**"No module named customtkinter"**
Run `pip install customtkinter` again

**"GitHub CLI not authenticated"**
Run `gh auth login` in Terminal

**App won't open / crashes**
Make sure you're in the right folder (`cd House_Gard`) before running `python main.py`
