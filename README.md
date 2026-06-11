# 🌿 Mindful Wellness Hub

An anxiety management and relaxation web application built with Flask.

## Features

- **Anxiety Logging**: Track your anxiety levels with a simple assessment questionnaire
- **Dashboard**: Visualize your anxiety trends over time with charts
- **Relaxation Tools**: 
  - Calm birdsong ambience for meditation
  - Guided breathing exercises
  - Interactive relaxation games (Color Match, Slow Count)
  - Mini games based on your anxiety level
- **User Authentication**: Secure login and registration system
- **Personalized Recommendations**: Get tailored wellness suggestions based on your anxiety level

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite (local) / MySQL (production)
- **Frontend**: Bootstrap 5, HTML, CSS, JavaScript
- **Authentication**: Flask-Login
- **Visualization**: Matplotlib

## Local Development

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd "anxiety ipd project 3sem 1"
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   python app.py
   ```

5. Open your browser and visit: `http://localhost:5000`

## Deployment on Render

### Prerequisites
- GitHub account with your repository pushed
- Render.com account

### Steps

1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo>
   git push -u origin main
   ```

2. **Deploy on Render**:
   - Go to [render.com](https://render.com)
   - Sign up/Log in with your GitHub account
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select the repository and branch (main)
   - Render will auto-detect the render.yaml configuration
   - Click "Create Web Service"

3. **Set Environment Variables** (if needed):
   - Go to your service dashboard
   - Click "Environment"
   - Add `SECRET_KEY` if not already set
   - Add `DATABASE_URL` for production database (optional)

4. **Access Your App**:
   - Your app will be deployed at: `https://<your-app-name>.onrender.com`

## Environment Variables

- `SECRET_KEY`: Flask secret key (auto-generated on Render)
- `DATABASE_URL`: Database connection string (uses SQLite by default)
- `PORT`: Server port (default: 5000)
- `MYSQL_URL`: MySQL database URL (optional)

## Notes

- The free tier on Render has some limitations (spins down after 15 minutes of inactivity)
- For production use with persistent database, consider upgrading or using a managed database service
- Birdsong audio is loaded from Internet Archive (archive.org)

## Project Structure

```
anxiety ipd project 3sem 1/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── render.yaml           # Render deployment configuration
├── templates/            # HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── login.html
│   ├── register.html
│   ├── log_anxiety.html
│   └── relaxation.html
├── static/              # CSS, images, and static files
│   ├── style.css
│   └── images/
└── instance/            # Instance folder (database, temp files)
```

## Support

For issues or questions, please open an issue on GitHub.

---

Made with care for your mental wellness 💙
