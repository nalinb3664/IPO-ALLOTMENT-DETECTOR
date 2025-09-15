# IPO Allotment Chance Detector 🎯

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)  
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)  
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)  
![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)  

A Flask web app that helps retail investors **estimate their chances of IPO allotment** using probability formulas, dynamic inputs, and interactive charts.  

---

## 🔍 Features  
- **Probability Calculator**  
  - Enter oversubscription and lots applied → get your chance of allotment.  
  - Formula used:  
    ```
    p = min(1, 1 / Oversubscription)
    P(at least 1 lot) = 1 - (1 - p)^m   # m = lots applied
    ```  
  - Multiple IPOs supported → combined probability across all.  

- **Dynamic IPO Input**  
  - Add/remove IPO rows easily.  

- **Interactive UI**  
  - Arial font + modern gradient background.  
  - Glassmorphism-style cards.  

- **Charts & Animations**  
  - Animated bar chart (Chart.js).  
  - Color-coded: green if probability ≥ 80%.  

---

## 🚀 Tech Stack  
- **Backend:** Python, Flask  
- **Frontend:** HTML, CSS, JavaScript  
- **Charts:** Chart.js  

---

## 📦 Installation  

```bash
# Clone repo
git clone https://github.com/your-username/ipo-allotment-detector.git
cd ipo-allotment-detector

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt

# Run app
python flask_ipo_probability_app.py
```

Now open your browser at:  
👉 `http://127.0.0.1:5000/`  

---

## 📊 Example  
- Oversubscription: **4x**  
- Lots applied: **1**  
- Probability = **25%**  

If you applied in **3 such IPOs**, combined probability ≈ **58%**.  

---

## 🧪 Running Tests  

```bash
pytest
```

---

## 🌍 Deployment  

For hosting (Render/Heroku):  
1. Add a `Procfile`:  
   ```
   web: gunicorn flask_ipo_probability_app:app
   ```  
2. Push to your hosting service.  

---

## 🤝 Contributing  

We welcome contributions!  

1. Fork this repo  
2. Create your branch (`git checkout -b feature/new-feature`)  
3. Commit changes (`git commit -m 'Added new feature'`)  
4. Push (`git push origin feature/new-feature`)  
5. Open a Pull Request 🎉  

---

## 📜 License  

MIT License — see [LICENSE](LICENSE) for details.  
