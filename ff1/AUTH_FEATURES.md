# Authentication Features Documentation

## 🎨 Animated Canvas Background

### Overview
The login and register pages now feature a beautiful animated geometric pattern background with a light yellow (#FFFACD) color scheme that creates a warm, welcoming atmosphere.

### Implementation Details

#### AnimatedBackground Component
Located at: `src/components/Auth/AnimatedBackground.tsx`

**Features:**
- Canvas-based geometric pattern animation
- Customizable background color (default: light yellow #FFFACD)
- Responsive design that adapts to window size
- Subtle transparency effects for depth
- Performance optimized with proper cleanup

**Pattern Design:**
- Triangular geometric sections arranged in a tessellating pattern
- Three color variations for visual interest:
  - `rgba(255, 250, 205, 0.3)` - Light yellow
  - `rgba(255, 255, 224, 0.2)` - Lighter yellow
  - `rgba(255, 248, 220, 0.25)` - Cornsilk

**Usage:**
```tsx
import AnimatedBackground from './AnimatedBackground';

<AnimatedBackground color="#FFFACD" />
```

### Integration with Auth Pages

Both Login and Register components now include:
1. Animated canvas background
2. Proper z-index layering (background at -z-10)
3. Relative positioning for proper stacking context
4. Overflow hidden to prevent scrollbars

## 🔐 Database Authentication

### Backend Configuration

#### Database Setup
- **Type**: SQLite (development) / PostgreSQL (production)
- **ORM**: SQLAlchemy
- **Location**: `api/database.py`

#### Authentication Flow

1. **Registration** (`POST /api/v1/auth/register`)
   - Creates new user in SQL database
   - Hashes password using bcrypt
   - Assigns default role: "employee"
   - Returns user information

2. **Login** (`POST /api/v1/auth/login`)
   - Validates credentials against database
   - Generates JWT access token (30 min expiry)
   - Generates JWT refresh token (7 days expiry)
   - Returns tokens for client storage

3. **Token Verification** (`GET /api/v1/auth/me`)
   - Validates JWT token
   - Retrieves user from database
   - Returns current user information

4. **Token Refresh** (`POST /api/v1/auth/refresh`)
   - Validates refresh token
   - Issues new access token
   - Maintains user session

### Frontend Integration

#### API Service
Located at: `src/services/api.ts`

**Authentication Methods:**
```typescript
// Register new user
apiService.register(userData)

// Login user
apiService.login(username, password)

// Get current user
apiService.getCurrentUser()

// Refresh token
apiService.refreshToken(refreshToken)
```

#### Auth Store
Located at: `src/store/authStore.ts`

**State Management:**
- Stores access and refresh tokens
- Manages user information
- Handles authentication state
- Provides login/logout actions

### Database Schema

#### Users Table
```sql
CREATE TABLE users (
    id VARCHAR PRIMARY KEY,
    username VARCHAR UNIQUE NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR,
    department VARCHAR NOT NULL,
    clearance_level VARCHAR NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

#### Roles Table
```sql
CREATE TABLE roles (
    id VARCHAR PRIMARY KEY,
    name VARCHAR UNIQUE NOT NULL,
    description VARCHAR,
    permissions TEXT
);
```

#### User-Role Association
```sql
CREATE TABLE user_roles (
    user_id VARCHAR REFERENCES users(id),
    role_id VARCHAR REFERENCES roles(id),
    PRIMARY KEY (user_id, role_id)
);
```

## 🚀 How to Use

### For Users

1. **Sign Up**
   - Navigate to `/register`
   - Fill in username, email, password, full name, and department
   - Click "Sign Up"
   - Redirected to login page

2. **Sign In**
   - Navigate to `/login`
   - Enter username and password
   - Click "Sign In"
   - Redirected to chat interface

3. **Toggle Between Forms**
   - Click "Sign up" link on login page
   - Click "Sign in" link on register page

### For Developers

#### Running the System

**Backend:**
```bash
# Start API server
python run_api.py

# API runs on http://localhost:8000
# Docs available at http://localhost:8000/docs
```

**Frontend:**
```bash
cd ff1
npm install --legacy-peer-deps
npm run dev

# Frontend runs on http://localhost:5173
```

#### Environment Variables

**Backend (.env):**
```env
DATABASE_URL=sqlite:///./dockey.db
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

**Frontend (ff1/.env):**
```env
VITE_API_URL=http://localhost:8000
```

## 🎨 Color Palette

### Light Yellow Theme
- **Primary Background**: `#FFFACD` (Light Yellow)
- **Pattern Variations**:
  - Light Yellow: `rgba(255, 250, 205, 0.3)`
  - Lighter Yellow: `rgba(255, 255, 224, 0.2)`
  - Cornsilk: `rgba(255, 248, 220, 0.25)`

### Blue Accent Colors (from main theme)
- **Dark Blue**: `#2C5EAD` (text, emphasis)
- **Bright Blue**: `#1591DC` (buttons, accents)
- **Medium Blue**: `#4BB8FA` (borders, highlights)
- **Light Blue**: `#C4E2F5` (backgrounds, cards)

## 🔧 Technical Details

### Performance Optimizations
1. Canvas cleanup on component unmount
2. Window resize event debouncing
3. Efficient pattern rendering algorithm
4. Minimal re-renders with proper React hooks

### Security Features
1. Password hashing with bcrypt
2. JWT token-based authentication
3. Secure HTTP-only cookie support
4. CORS configuration for API security
5. SQL injection prevention via ORM
6. XSS protection in React

### Browser Compatibility
- Modern browsers with Canvas API support
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 📝 Notes

- The animated background is purely decorative and doesn't affect performance
- Database is automatically initialized on first run
- Default admin user is created if database is empty
- Tokens are stored in localStorage (consider httpOnly cookies for production)
- The pattern animation is static (no continuous animation) for better performance

## 🐛 Troubleshooting

### Canvas Not Showing
- Check browser console for errors
- Verify Canvas API support
- Ensure proper z-index layering

### Authentication Failing
- Verify backend is running on port 8000
- Check CORS configuration
- Verify database connection
- Check .env file configuration

### Database Issues
- Delete `dockey.db` to reset database
- Check file permissions
- Verify SQLAlchemy installation

---

**Built with ❤️ using React, TypeScript, Canvas API, FastAPI, and SQLAlchemy**