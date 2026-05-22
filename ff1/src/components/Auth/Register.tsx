import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FiMail, FiLock, FiUser, FiEye, FiEyeOff, FiBriefcase } from 'react-icons/fi';
import { apiService } from '../../services/api';
import toast from 'react-hot-toast';
import AnimatedBackground from './AnimatedBackground';

const Register: React.FC = () => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    full_name: '',
    department: 'engineering',
    roles: ['employee'],
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (formData.password !== formData.confirmPassword) {
      toast.error('Passwords do not match');
      return;
    }

    setIsLoading(true);

    try {
      await apiService.register({
        username: formData.username,
        email: formData.email,
        password: formData.password,
        full_name: formData.full_name,
        department: formData.department,
        roles: formData.roles,
      });
      
      toast.success('Registration successful! Please login.');
      navigate('/login');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Registration failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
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
            Create Account
          </h2>
          <p className="text-[#1591DC] text-center mb-8">
            Join the RAG System
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Username */}
            <div>
              <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                Username
              </label>
              <div className="relative">
                <FiUser className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                <input
                  type="text"
                  name="username"
                  value={formData.username}
                  onChange={handleChange}
                  className="w-full pl-10 pr-4 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  placeholder="Choose a username"
                  required
                />
              </div>
            </div>

            {/* Email */}
            <div>
              <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                Email
              </label>
              <div className="relative">
                <FiMail className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  className="w-full pl-10 pr-4 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  placeholder="Enter your email"
                  required
                />
              </div>
            </div>

            {/* Full Name */}
            <div>
              <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                Full Name
              </label>
              <div className="relative">
                <FiUser className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                <input
                  type="text"
                  name="full_name"
                  value={formData.full_name}
                  onChange={handleChange}
                  className="w-full pl-10 pr-4 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  placeholder="Enter your full name"
                />
              </div>
            </div>

            {/* Department */}
            <div>
              <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                Department
              </label>
              <div className="relative">
                <FiBriefcase className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                <select
                  name="department"
                  value={formData.department}
                  onChange={handleChange}
                  className="w-full pl-10 pr-4 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  required
                >
                  <option value="executive">Executive</option>
                  <option value="finance">Finance</option>
                  <option value="hr">HR</option>
                  <option value="engineering">Engineering</option>
                  <option value="security">Security</option>
                </select>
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
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  className="w-full pl-10 pr-12 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  placeholder="Create a password"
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

            {/* Confirm Password */}
            <div>
              <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                Confirm Password
              </label>
              <div className="relative">
                <FiLock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                <input
                  type={showConfirmPassword ? 'text' : 'password'}
                  name="confirmPassword"
                  value={formData.confirmPassword}
                  onChange={handleChange}
                  className="w-full pl-10 pr-12 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                  placeholder="Confirm your password"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-[#1591DC] hover:text-[#2C5EAD]"
                >
                  {showConfirmPassword ? <FiEyeOff /> : <FiEye />}
                </button>
              </div>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={isLoading}
              className="w-full py-3 bg-gradient-to-r from-[#1591DC] to-[#4BB8FA] text-white rounded-lg font-medium hover:from-[#2C5EAD] hover:to-[#1591DC] focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:ring-offset-2 focus:ring-offset-white disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg"
            >
              {isLoading ? 'Creating account...' : 'Sign Up'}
            </button>
          </form>

          {/* Login Link with emphasis on "in" */}
          <p className="mt-6 text-center text-[#2C5EAD] text-base">
            Already have an account?{' '}
            <Link
              to="/login"
              className="text-[#1591DC] hover:text-[#4BB8FA] font-semibold transition-colors"
            >
              Sign <span className="underline decoration-2 decoration-[#4BB8FA]">in</span>
            </Link>
            {' '}(Click on "in" to login)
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

export default Register;

// Made with Bob