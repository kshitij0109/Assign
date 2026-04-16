# 🚀 QUICK START GUIDE - BookTalligence Frontend

**Get the React frontend up and running in 5 minutes!**

---

## ⚡ Prerequisites

- ✅ Node.js 16+ (verify with `node --version`)
- ✅ npm (verify with `npm --version`)
- ✅ **Backend running** on `http://localhost:8000`
  - Run: `python manage.py runserver` in the backend directory

---

## 🎯 Installation (5 minutes)

### Step 1: Navigate to Frontend Directory

```bash
cd /Users/kshitij.jadhav/Desktop/assign/booktalligence-web
```

### Step 2: Install Dependencies

```bash
npm install
```

This will install:
- React 18
- React Router v6
- Axios
- Tailwind CSS
- Vite

**Time**: ~2 minutes (first time only)

### Step 3: Start Development Server

```bash
npm run dev
```

**Output**:
```
  VITE v5.0.2  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

### Step 4: Open in Browser

Go to: **http://localhost:5173**

---

## 🔓 Login

**Demo Credentials** (pre-created in backend):
```
Username: admin
Password: BookAI@2024
```

---

## 📖 What to Try

### 1️⃣ Dashboard - Browse Books
- View all 12 mock books
- Search by title/author
- Filter by genre
- Sort by rating
- Click books for details

### 2️⃣ Book Details
- See AI insights (summary, genre, sentiment)
- View recommendations
- Links to Goodreads

### 3️⃣ Ask Question (RAG Feature!) ⭐
- Go to "Ask Question"
- Try: "What books teach personal growth?"
- Get AI-powered answer from relevant books!

### 4️⃣ Query History
- View all past questions
- See answers and sources
- Delete queries

---

## 🛠️ Common Commands

### Development
```bash
npm run dev      # Start dev server (hot reload)
npm run build    # Build for production
npm run preview  # Preview production build
```

### Troubleshooting
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Kill dev server and restart
# Ctrl+C, then:
npm run dev

# Check if backend is running
curl http://localhost:8000/api/books/
```

---

## 🔧 Environment Setup

Create `.env` file (optional, defaults already set):

```bash
cp .env.example .env
```

**Contents** (.env):
```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## ✅ Verify Everything Works

### Test 1: Check Backend Connection
```bash
curl -X GET http://localhost:8000/api/books/ \
  -H "Authorization: Bearer your-token"
```

### Test 2: Check Frontend Loads
- Open http://localhost:5173 in browser
- Should see login page

### Test 3: Login
- Username: `admin`
- Password: `BookAI@2024`
- Should redirect to dashboard with 12 books

### Test 4: Test RAG (Main Feature!)
- Click "Ask Question"
- Try: "What's the best book for learning?"
- Should get AI answer

---

## 📁 Project Structure (Quick Reference)

```
booktalligence-web/
├── src/
│   ├── pages/
│   │   ├── Login.jsx              # Login page
│   │   ├── Dashboard.jsx          # Book listing
│   │   ├── BookDetail.jsx         # Book details + insights
│   │   ├── QueryInterface.jsx     # RAG queries (MAIN!)
│   │   └── QueryHistory.jsx       # Past queries
│   ├── services/
│   │   ├── apiClient.js           # API requests
│   │   ├── authService.js         # Login/register
│   │   ├── booksService.js        # Book data
│   │   └── queryService.js        # RAG queries
│   ├── components/
│   │   ├── Layout.jsx             # Main layout
│   │   ├── Header.jsx             # Top nav
│   │   ├── BookCard.jsx           # Book display
│   │   └── PrivateRoute.jsx       # Auth protection
│   ├── App.jsx                    # Main app
│   ├── main.jsx                   # Entry point
│   └── index.css                  # Styles
├── package.json                   # Dependencies
├── vite.config.js                 # Vite setup
├── tailwind.config.js             # Tailwind setup
└── README.md                      # Full docs
```

---

## 🐛 Common Issues & Fixes

### Issue: "Cannot GET /api/books"
**Fix**: Backend not running. Run in backend directory:
```bash
python manage.py runserver
```

### Issue: "CORS error"
**Fix**: Backend CORS not enabled. Check Django settings for django-cors-headers

### Issue: "Login fails"
**Fix**: Wrong credentials or backend not responding. Try:
```bash
curl http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"BookAI@2024"}'
```

### Issue: "Blank page after login"
**Fix**: Clear browser cache and localStorage
```javascript
// In browser console:
localStorage.clear()
location.reload()
```

### Issue: "Hot reload not working"
**Fix**: Restart dev server
```bash
# Ctrl+C to stop
npm run dev
```

---

## 📊 Frontend Architecture

```
Browser (React)
    ↓
React Router (navigation)
    ↓
Page Components (Dashboard, Query, etc.)
    ↓
Service Layer (apiClient, authService, etc.)
    ↓
Axios with Interceptors
    ↓
Django Backend (http://localhost:8000)
    ↓
Response → Update State → Re-render
```

---

## 🎨 Styling

All styling uses **Tailwind CSS**:
- Responsive breakpoints
- Custom utilities
- Dark mode ready
- No additional CSS needed

Example classes:
```html
<button class="btn btn-primary">Submit</button>
<div class="grid grid-cols-4 gap-4">...</div>
<p class="text-gray-600 text-sm">...</p>
```

---

## 🔐 Authentication

### Flow:
1. Enter credentials on login page
2. API returns access + refresh tokens
3. Tokens stored in localStorage
4. Auto-added to API requests
5. Auto-refresh when expiring

### Protected Routes:
- All pages except login/register require valid token
- Automatic redirect to login if expired

---

## 🚀 Production Build

```bash
# Create optimized build
npm run build

# Output directory: dist/

# Preview production build
npm run preview

# Deploy to Vercel/Netlify
# (See README.md for full instructions)
```

---

## 📱 Responsive Design

Frontend works on:
- 📱 **Mobile** (< 640px)
- 📱 **Tablet** (640px - 1024px)  
- 🖥️ **Desktop** (1024px+)

Try resizing browser window!

---

## 🎓 Learning Resources

### Frontend Code
- Start with: `src/pages/Login.jsx`
- Read: `src/App.jsx` for routing
- Study: `src/services/apiClient.js` for API setup

### Documentation
- Full guide: [README.md](README.md)
- API reference: [PHASE3_FRONTEND_COMPLETE.md](PHASE3_FRONTEND_COMPLETE.md)
- Backend docs: In `booktalligence/` directory

### References
- [React Docs](https://react.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [React Router](https://reactrouter.com)

---

## ✨ What's Included

✅ 6 fully functional pages  
✅ 5 reusable components  
✅ 4 API service modules  
✅ JWT authentication  
✅ Book search & filters  
✅ AI insights display  
✅ **RAG query interface** (ask AI about books!)  
✅ Query history  
✅ Responsive design  
✅ Error handling  
✅ Loading states  
✅ Production ready  

---

## 🎯 Next Steps

### Immediate (Now)
1. ✅ npm install
2. ✅ npm run dev
3. ✅ Login with admin/BookAI@2024
4. ✅ Try asking a question!

### Short Term (Optional)
- [ ] Explore code in src/pages/
- [ ] Modify styling in src/index.css
- [ ] Add more filters
- [ ] Deploy to Vercel/Netlify

### Long Term (Optional)
- [ ] Add dark mode
- [ ] Implement user favorites
- [ ] Add more pages
- [ ] Setup backend for production

---

## 📞 Troubleshooting Checklist

Before asking for help, check:

- [ ] Backend running? (`http://localhost:8000` accessible)
- [ ] Node.js installed? (`node --version`)
- [ ] npm installed? (`npm --version`)
- [ ] npm install completed? (node_modules exists)
- [ ] Port 5173 available? (not in use)
- [ ] Port 8000 available? (backend not conflicting)
- [ ] .env file exists? (or using defaults)
- [ ] No console errors? (check browser DevTools)
- [ ] Network requests successful? (check Network tab)

---

## 🎉 You're Ready!

Everything is set up and ready to use. Just:

```bash
npm run dev
```

Then open **http://localhost:5173** and start exploring! 🚀

---

## 📧 Quick Reference

| What | Where |
|------|-------|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Admin Panel | http://localhost:8000/admin |
| Login Credentials | admin / BookAI@2024 |
| Dev Server | `npm run dev` |
| Build | `npm run build` |

---

**Status**: ✅ **READY TO USE**  
**Backend**: 🟢 Running  
**Frontend**: 🟢 Ready  

Enjoy exploring BookTalligence! 📚✨
