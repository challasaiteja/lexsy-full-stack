# Legal Document Filler

An AI-powered web application that automatically identifies and fills placeholders in legal documents through an intuitive conversational interface.

**Live Demo**: Deploy to Vercel + Render for free (see deployment section)

---

## ✨ Features

- 📄 **Document Upload** - Drag-and-drop interface for .docx files
- 🤖 **AI-Powered Detection** - Automatically identifies any placeholder format using OpenAI
- 💬 **Conversational Interface** - Natural chat experience to fill document fields
- 📊 **Progress Tracking** - Visual progress bar showing completion status
- 📥 **Download** - Get your completed document with original formatting preserved
- 🎨 **Modern UI** - Beautiful, responsive design with TailwindCSS

---

## 🏗️ Architecture

**Frontend**: React + Vite + TailwindCSS  
**Backend**: Python FastAPI  
**AI**: OpenAI GPT-4o-mini  
**Document Processing**: python-docx

```
lexsy-full-stack/
├── backend/
│   ├── services/
│   │   ├── ai_service.py         # OpenAI integration
│   │   ├── document_parser.py    # Parse .docx files
│   │   └── document_generator.py # Generate completed docs
│   ├── main.py                   # FastAPI app
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── services/            # API client
│   │   └── App.jsx
│   └── package.json
└── sample-documents/            # Test templates
```

---

## 🚀 Quick Start (5 Minutes)

### Prerequisites

- **Node.js 18+** - [Download](https://nodejs.org/)
- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **OpenAI API Key** - [Get one here](https://platform.openai.com/api-keys)

### 1. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

**Edit `.env` and add your OpenAI API key:**
```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
FRONTEND_URL=http://localhost:5173
```

**Start the backend:**
```bash
python main.py
```

✅ Backend running at `http://localhost:8000`

### 2. Frontend Setup (New Terminal)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

✅ Frontend running at `http://localhost:5173`

### 3. Test It Out

1. Open `http://localhost:5173` in your browser
2. Upload a .docx file with placeholders (see `sample-documents/`)
3. Chat with the AI to fill in the placeholders
4. Download your completed document

---

## 📝 Creating Test Documents

Placeholders can be in any format:
- `[CLIENT NAME]`, `{{DATE}}`, `<EMAIL>`
- `____`, `[Insert Here]`
- `COMPANY_NAME`, `CONTRACT_DATE`

The AI automatically detects them all!

**Sample Contract**: See `sample-documents/sample-contract.md` for a template example.

---

## 🌐 Production Deployment

### Deploy Backend (Free - Render or Railway)

#### Option 1: Render (Recommended)

1. **Sign up**: [render.com](https://render.com)
2. **New Web Service** → Connect your GitHub repo
3. **Configuration**:
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. **Environment Variables**:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `FRONTEND_URL`: `*` (update after frontend deployment)
5. **Deploy** (free tier) ✅

#### Option 2: Railway

1. **Sign up**: [railway.app](https://railway.app)
2. **New Project** → Deploy from GitHub
3. **Add Environment Variables**:
   - `OPENAI_API_KEY`: Your OpenAI API key
4. Railway auto-detects `Procfile` and deploys ✅

**Note your backend URL**: `https://your-app.onrender.com` or similar

---

### Deploy Frontend (Free - Vercel)

```bash
# Install Vercel CLI
npm install -g vercel

# Navigate to frontend
cd frontend

# Deploy
vercel
```

Follow the prompts, then:

1. **Add Environment Variable** in Vercel Dashboard:
   - `VITE_API_URL` = Your backend URL from above
2. **Redeploy**: `vercel --prod`

**Your app is live!** 🎉

---

### Update Backend CORS

Go back to Render/Railway dashboard and update:
```
FRONTEND_URL=https://your-app.vercel.app
```

Redeploy if needed.

---

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/api/upload` | Upload & analyze document |
| `POST` | `/api/chat` | Send message to fill placeholders |
| `POST` | `/api/generate` | Generate completed document |
| `GET` | `/api/download/{session_id}` | Download completed document |
| `DELETE` | `/api/session/{session_id}` | Cleanup session |

---

## 🛠️ Development Tips

### Auto-Reload Backend

For automatic reloading on code changes:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Debugging

**Backend**: Check terminal running `python main.py`  
**Frontend**: Open browser DevTools (F12) → Console

### Common Issues

**Backend won't start:**
- Verify virtual environment is activated
- Check `.env` file has correct format (no quotes)
- Ensure OpenAI API key is valid

**Frontend can't connect:**
- Verify backend is running on port 8000
- Check `VITE_API_URL` in frontend `.env`
- Clear browser cache

**Type errors with numeric values:**
- Restart backend after code changes
- The app now accepts any type (string, number, etc.)

---

## 💰 Cost Breakdown

### Development: **FREE**
- All frameworks are open source

### Production: **~$0-5/month**
- **Backend (Render)**: Free tier (750 hours/month)
- **Frontend (Vercel)**: Free tier (100GB bandwidth)
- **OpenAI API**: ~$0.002 per document (pay-as-you-go)

**Estimated monthly cost for low traffic**: < $5

---

## 🧪 Tech Stack

### Backend
- FastAPI 0.104.1
- Uvicorn 0.24.0
- python-docx 1.1.0
- OpenAI 1.54.0
- python-multipart, python-dotenv, aiofiles

### Frontend
- React 18.2.0
- Vite 5.0.8
- TailwindCSS 3.3.6
- Axios 1.6.2
- React Icons 4.12.0

### AI
- OpenAI GPT-4o-mini (cost-effective and fast)

---

## 🔐 Security Notes

- Never commit `.env` files
- Rotate API keys regularly
- For production: Use Redis/database instead of memory sessions
- Implement rate limiting
- Add file size validation (currently 10MB max)
- Use HTTPS only (free with Vercel/Render)

---

## 🎯 How It Works

1. **Upload** - User uploads a .docx document
2. **AI Analysis** - GPT-4o-mini scans the document and identifies all placeholders
3. **Conversation** - User chats naturally with the AI to provide values
4. **Extraction** - AI extracts values from casual conversation
5. **Generation** - Creates new document with values filled in
6. **Download** - User downloads the completed document

All while preserving the original document's formatting! ✨

---

## 📚 Placeholder Detection

The AI intelligently detects placeholders in various formats:

**Brackets**: `[CLIENT_NAME]`, `{{DATE}}`, `<EMAIL>`  
**Blanks**: `________`, `[Insert Date Here]`  
**All Caps**: `COMPANY_NAME`, `CONTRACT_DATE`  
**Descriptive**: `Client Full Legal Name`

No manual configuration needed - it just works!

---

## 🚧 Future Enhancements

- [ ] Support for PDF and .doc formats
- [ ] User authentication & document history
- [ ] Template library with common legal documents
- [ ] Batch document processing
- [ ] Export to multiple formats (PDF, HTML)
- [ ] Document comparison/versioning
- [ ] Real-time collaboration
- [ ] Custom AI prompts per document type

---

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Open issues for bugs or feature requests
- Submit pull requests
- Improve documentation
- Add more sample templates

---

## 📄 License

MIT License - Free to use for personal and commercial projects.

---

## 🆘 Need Help?

1. Check this README thoroughly
2. Verify all environment variables are set
3. Check logs in terminal/browser console
4. Ensure backend and frontend are both running
5. Try restarting both servers

Still stuck? Open an issue on GitHub with:
- Error messages
- Steps to reproduce
- Your environment (OS, Node version, Python version)

---

## 🎉 Success!

If you've made it this far and everything works, congratulations! 🎊

You now have a fully functional AI-powered legal document filler that you can:
- Use locally for free
- Deploy to the cloud for free (with usage limits)
- Customize for your specific needs
- Share with others

**Built with**: React • FastAPI • OpenAI • TailwindCSS  
**Deployment**: Vercel + Render (100% free)  
**Time to deploy**: ~15 minutes

---

**Happy document filling!** 🚀
