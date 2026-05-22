import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FiMail, FiLock, FiEye, FiEyeOff } from 'react-icons/fi';
import { useAuthStore } from '../../store/authStore';
import { apiService } from '../../services/api';
import toast from 'react-hot-toast';
import AnimatedBackground from './AnimatedBackground';

const Login: React.FC = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  
  const navigate = useNavigate();
  const { login } = useAuthStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const tokenResponse = await apiService.login(username, password);
      const userResponse = await apiService.getCurrentUser();
      
      login(tokenResponse.access_token, tokenResponse.refresh_token, userResponse);
      toast.success('Welcome back!');
      navigate('/chat');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Login failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      {/* Animated Canvas Background */}
      <AnimatedBackground color="#FFFACD" />
      
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md"
      >
        <div className="bg-white rounded-2xl shadow-2xl p-8 border-2 border-[#4BB8FA]">
          {/* Logo */}
          <div className="flex justify-center mb-8">
            <div className="w-16 h-16 rounded-full bg-gradient-to-r from-[#1591DC] to-[#4BB8FA] flex items-center justify-center shadow-lg">
              <span className="text-white font-bold text-2xl">R</span>
            </div>
          </div>

          <h2 className="text-3xl font-bold text-[#2C5EAD] text-center mb-2">
            Welcome Back
          </h2>
          <p className="text-[#1591DC] text-center mb-8">
            Sign in to access RAG System
          </p>

          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Username */}
            <div>
              <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                Username
              </label>
              <div className="relative">
                <FiMail className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="w-full pl-10 pr-4 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  placeholder="Enter your username"
                  required
                />
              </div>
            </div>

            {/* Password */}
            <div>
              <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                Password
              </label>
              <div className="relative">
                <FiLock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pl-10 pr-12 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  placeholder="Enter your password"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-[#1591DC] hover:text-[#2C5EAD]"
                >
                  {showPassword ? <FiEyeOff /> : <FiEye />}
                </button>
              </div>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-3 bg-gradient-to-r from-[#1591DC] to-[#4BB8FA] text-white rounded-lg font-medium hover:from-[#2C5EAD] hover:to-[#1591DC] focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:ring-offset-2 focus:ring-offset-white disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg"
            >
              {isLoading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          {/* Forgot Password Link */}
          <div className="mt-4 text-center">
            <Link
              to="/forgot-password"
              className="text-sm text-[#1591DC] hover:text-[#4BB8FA] hover:underline"
            >
              Forgot your password?
            </Link>
          </div>

          {/* Register Link with emphasis on "up" */}
          <p className="mt-6 text-center text-[#2C5EAD] text-base">
            Don't have an account?{' '}
            <Link
              to="/register"
              className="text-[#1591DC] hover:text-[#4BB8FA] font-semibold transition-colors"
            >
              Sign <span className="underline decoration-2 decoration-[#4BB8FA]">up</span>
            </Link>
            {' '}(Click on "up" to register)
          </p>
        </div>

        {/* Footer */}
        <p className="mt-8 text-center text-[#2C5EAD] text-sm">
          © 2024 RAG System. All rights reserved.
        </p>
      </motion.div>
    </div>
  );
};

export default Login;

// Made with Bob
