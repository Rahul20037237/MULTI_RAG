# DOCKEY'S React Frontend

Modern, theme-based chat interface for the DOCKEY'S RAG system.

## 🚀 Features

- ✅ **Modern UI**: Dark theme with gradient accents
- ✅ **Real-time Chat**: Interactive chat interface with markdown support
- ✅ **Authentication**: Login/Register with JWT tokens
- ✅ **Model Selection**: Switch between online/offline AI models
- ✅ **API Key Management**: Secure storage of API keys
- ✅ **Document Management**: Upload and manage documents
- ✅ **RBAC**: Role-based access control
- ✅ **Responsive Design**: Works on all devices
- ✅ **Type-Safe**: Full TypeScript support

## 📦 Installation

### Prerequisites

- Node.js 18+ and npm
- Backend API running on http://localhost:8000

### Setup

```bash
# Navigate to frontend directory
cd D:\WORKSPACE\FRONT_END\ff1

# Install dependencies
npm install

# Create environment file
echo "VITE_API_URL=http://localhost:8000" > .env

# Start development server
npm run dev
```

The app will be available at http://localhost:3000

## 🏗️ Project Structure

```
src/
├── components/
│   ├── Auth/
│   │   ├── Login.tsx           # Login page
│   │   └── Register.tsx        # Registration page
│   ├── Chat/
│   │   └── ChatInterface.tsx   # Main chat interface
│   ├── Documents/
│   │   └── DocumentManager.tsx # Document management
│   ├── Settings/
│   │   └── ModelSettings.tsx   # Model configuration
│   └── Layout/
│       └── Layout.tsx          # Main layout wrapper
├── services/
│   └── api.ts                  # API service layer
├── store/
│   ├── authStore.ts            # Authentication state
│   └── chatStore.ts            # Chat state
├── App.tsx                     # Main app component
└── main.tsx                    # Entry point
```

## 🎨 Theme Configuration

The app uses a custom dark theme with Tailwind CSS:

- **Primary Color**: Blue (#0ea5e9)
- **Dark Background**: Gradient from #0f172a to #1e293b
- **Accent Colors**: Customizable in `tailwind.config.js`

## 🔌 API Integration

The frontend connects to the backend API at `http://localhost:8000`. All API calls are handled through the `apiService` class in `src/services/api.ts`.

### Available Endpoints

- **Auth**: `/api/v1/auth/*`
- **Documents**: `/api/v1/documents/*`
- **Query**: `/api/v1/query/*`
- **Models**: `/api/v1/models/*`
- **Admin**: `/api/v1/admin/*`

## 🔐 Authentication Flow

1. User logs in with username/password
2. Backend returns JWT access token and refresh token
3. Tokens stored in Zustand store (persisted to localStorage)
4. Access token sent with every API request
5. Automatic token refresh on expiration

## 💬 Chat Interface

The chat interface supports:

- **Markdown rendering**: Code blocks, lists, links, etc.
- **Syntax highlighting**: For code snippets
- **Source citations**: Shows document sources
- **Real-time responses**: Streaming-like experience
- **Message history**: Persistent chat history

## ⚙️ Model Settings

Users can:

- Add online models (Groq, OpenAI)
- Configure local models (GGUF, PyTorch)
- Manage API keys securely
- Set default model
- Switch models on-the-fly

## 📄 Document Management

Features:

- Upload documents (PDF, CSV, JSON, MD, TXT)
- Set classification levels
- Assign access roles
- View accessible documents
- Delete documents

## 🧪 Development

### Available Scripts

```bash
# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run linter
npm run lint
```

### Environment Variables

Create a `.env` file:

```env
VITE_API_URL=http://localhost:8000
```

## 🚀 Production Build

```bash
# Build optimized production bundle
npm run build

# Output will be in dist/ directory
# Serve with any static file server
```

### Deploy with Nginx

```nginx
server {
    listen 80;
    server_name your-domain.com;
    root /path/to/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

## 🎯 Key Components

### ChatInterface

Main chat component with:
- Message rendering
- Input handling
- API integration
- Loading states
- Error handling

### ModelSettings

Model configuration UI:
- List available models
- Add new models
- Manage API keys
- Set default model

### DocumentManager

Document management:
- Upload interface
- Document list
- Access control
- Delete functionality

## 🔧 Customization

### Change Theme Colors

Edit `tailwind.config.js`:

```javascript
theme: {
  extend: {
    colors: {
      primary: {
        500: '#your-color',
        // ...
      }
    }
  }
}
```

### Add New Routes

1. Create component in `src/components/`
2. Add route in `src/App.tsx`
3. Add navigation in `src/components/Layout/Layout.tsx`

## 📱 Responsive Design

The app is fully responsive:

- **Mobile**: Optimized for small screens
- **Tablet**: Adaptive layout
- **Desktop**: Full-featured interface

## 🐛 Troubleshooting

### API Connection Issues

```bash
# Check if backend is running
curl http://localhost:8000/health

# Check CORS settings in backend
# Ensure frontend URL is in CORS_ORIGINS
```

### Build Errors

```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Clear Vite cache
rm -rf node_modules/.vite
```

### TypeScript Errors

```bash
# Install missing type definitions
npm install --save-dev @types/react @types/react-dom
```

## 📚 Dependencies

### Core

- **React 18**: UI library
- **TypeScript**: Type safety
- **Vite**: Build tool
- **Tailwind CSS**: Styling

### State Management

- **Zustand**: Lightweight state management
- **Zustand Persist**: State persistence

### UI Components

- **Framer Motion**: Animations
- **React Icons**: Icon library
- **React Hot Toast**: Notifications
- **React Markdown**: Markdown rendering
- **React Syntax Highlighter**: Code highlighting

### HTTP Client

- **Axios**: API requests with interceptors

### Routing

- **React Router DOM**: Client-side routing

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Submit pull request

## 📄 License

Proprietary - All rights reserved

## 🆘 Support

For issues or questions:
- Check backend logs
- Verify API connectivity
- Review browser console
- Check network tab in DevTools

---

**Built with ❤️ using React, TypeScript, and Tailwind CSS**
