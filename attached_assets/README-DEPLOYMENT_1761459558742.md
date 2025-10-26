# Sydney Motorbike Rental - Deployment Guide

## 📦 What's Included

This is a complete **Node.js + React** application for managing a motorbike rental business in Sydney. The app includes:

- Customer Management
- Bike Inventory
- Rental Tracking
- Service History
- Payments & Expenses
- Bike Swaps
- Parts Inventory
- Registration Fees (Rego)
- Insurance Tracking
- Customer Inquiries

## 🚀 Quick Start

### Prerequisites

- **Node.js 18+** (download from https://nodejs.org/)
- **npm** (comes with Node.js)
- A **PostgreSQL database** (or use SQLite for testing)

### Installation Steps

1. **Extract the ZIP file** to your desired location

2. **Install dependencies:**
```bash
npm install
```

3. **Set up environment variables:**
Create a `.env` file in the root directory:
```env
# Database (choose one)
DATABASE_URL=postgresql://user:password@localhost:5432/rental_db
# OR for SQLite (development only):
# DATABASE_URL=file:./rental-data.sqlite

# Session Secret (generate a random string)
SESSION_SECRET=your-super-secret-key-change-this

# Server Port (optional, defaults to 5000)
PORT=5000
```

4. **Set up the database:**
```bash
npm run db:push
```

5. **Start the application:**
```bash
# Development mode (with hot reload)
npm run dev

# Production mode
npm run build
npm start
```

6. **Open in browser:**
Navigate to `http://localhost:5000`

---

## 🔐 Setting Up Gmail Login (Google OAuth)

To add Gmail login to your application, follow these steps:

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Google+ API** or **Google Identity Services**

### Step 2: Configure OAuth Consent Screen

1. In Google Cloud Console, go to **APIs & Services** > **OAuth consent screen**
2. Choose **External** user type
3. Fill in:
   - App name: "Sydney Motorbike Rental"
   - User support email: your email
   - Developer contact: your email
4. Add scopes: `email`, `profile`, `openid`
5. Save and continue

### Step 3: Create OAuth Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click **Create Credentials** > **OAuth 2.0 Client ID**
3. Choose **Web application**
4. Add authorized redirect URIs:
   - `http://localhost:5000/auth/google/callback` (for local testing)
   - `https://yourdomain.com/auth/google/callback` (for production)
5. Save and copy:
   - **Client ID**
   - **Client Secret**

### Step 4: Install OAuth Packages

```bash
npm install passport passport-google-oauth20 express-session
npm install --save-dev @types/passport @types/passport-google-oauth20
```

### Step 5: Add to Environment Variables

Add to your `.env` file:
```env
GOOGLE_CLIENT_ID=your-client-id-here
GOOGLE_CLIENT_SECRET=your-client-secret-here
GOOGLE_CALLBACK_URL=http://localhost:5000/auth/google/callback
```

### Step 6: Implementation Code

I can help you implement the Google OAuth code if you'd like! Just let me know.

---

## 📁 Project Structure

```
sydney-motorbike-rental/
├── client/              # React frontend
│   ├── src/
│   │   ├── pages/       # Page components
│   │   ├── components/  # Reusable UI components
│   │   ├── hooks/       # Custom React hooks
│   │   └── lib/         # Utilities
│   └── index.html
├── server/              # Express backend
│   ├── routes.ts        # API routes
│   ├── storage.ts       # Database operations
│   └── index.ts         # Server entry point
├── shared/              # Shared types
│   └── schema.ts        # Database schema & types
└── package.json         # Dependencies

```

## 🗄️ Database Options

### Option 1: PostgreSQL (Recommended for Production)

Install PostgreSQL:
- **Windows:** https://www.postgresql.org/download/windows/
- **Mac:** `brew install postgresql`
- **Linux:** `sudo apt-get install postgresql`

Create database:
```bash
createdb rental_db
```

Update DATABASE_URL in `.env`:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/rental_db
```

### Option 2: SQLite (Development Only)

The included `rental-data.sqlite` file can be used for testing:
```env
DATABASE_URL=file:./rental-data.sqlite
```

**Note:** SQLite is not recommended for production use.

---

## 🌐 Deployment Options

### Deploy to Heroku

1. Install Heroku CLI
2. Create app: `heroku create your-app-name`
3. Add PostgreSQL: `heroku addons:create heroku-postgresql:mini`
4. Set environment variables:
   ```bash
   heroku config:set SESSION_SECRET=your-secret
   heroku config:set GOOGLE_CLIENT_ID=your-client-id
   heroku config:set GOOGLE_CLIENT_SECRET=your-secret
   ```
5. Deploy: `git push heroku main`

### Deploy to DigitalOcean App Platform

1. Connect your GitHub repository
2. Configure:
   - Build command: `npm install && npm run build`
   - Run command: `npm start`
3. Add environment variables in the dashboard
4. Deploy

### Deploy to AWS EC2

1. Launch Ubuntu EC2 instance
2. Install Node.js and PostgreSQL
3. Clone/upload your code
4. Install dependencies: `npm install`
5. Build: `npm run build`
6. Use PM2 to run: `pm2 start npm --name "rental-app" -- start`
7. Configure nginx as reverse proxy

---

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

### Database Connection Issues
- Check DATABASE_URL is correct
- Ensure PostgreSQL is running: `pg_isready`
- Check database exists: `psql -l`

### Build Errors
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

---

## 📞 Support

For questions or issues:
1. Check the troubleshooting section above
2. Review error messages in the console
3. Ensure all environment variables are set correctly

---

## 📝 License

This application is provided as-is for your business use.

---

## 🎉 You're All Set!

Your Sydney Motorbike Rental application is ready to use. Start the server and begin managing your rental business!
