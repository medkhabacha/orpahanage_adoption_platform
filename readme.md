# SafeHaven Adoption Registry 🛡️



SafeHaven is a secure, automated web platform designed to match children in need with safe, loving families. Built with a focus on child protection, the system includes an automated **Risk Assessment Module** (the "Anti-Hisoka" protocol) that evaluates adopter profiles and blocks high-risk individuals before they can enter the matching pool.

## 🌟 Features

* **Automated Threat Detection:** Evaluates incoming adopters based on criminal records, psychological stability scores, and known threat signatures to block malicious actors.
* **Smart Matching Algorithm:** Calculates a compatibility percentage between a child's specific needs (e.g., "Medical care", "Energetic") and an approved adopter's living environment.
* **Secure Dashboard:** A modern, responsive UI built with vanilla CSS and Flask templates, featuring visual badges for cleared/blocked users.
* **Data Isolation:** The database strictly isolates flagged accounts, ensuring the matching engine only ever processes fully vetted and approved families.

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Database:** SQLite, Flask-SQLAlchemy
* **Frontend:** HTML5, CSS3 (Modern custom variables and flexbox grid)

## 🚀 Installation & Setup

1. **Prerequisites:** Ensure you have Python 3.x installed on your machine.
2. **Install Dependencies:** Open your terminal and install Flask and SQLAlchemy:
   ```bash
   pip install Flask Flask-SQLAlchemy