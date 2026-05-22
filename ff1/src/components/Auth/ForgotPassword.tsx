import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { FiMail, FiArrowLeft } from 'react-icons/fi';
import toast from 'react-hot-toast';
import AnimatedBackground from './AnimatedBackground';

const ForgotPassword: React.FC = () => {
  const [email, setEmail] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [emailSent, setEmailSent] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      // Simulate API call for password reset
      await new Promise(resolve => setTimeout(resolve, 1500));
      
      // In a real application, you would call your API here:
      // await apiService.requestPasswordReset(email);
      
      setEmailSent(true);
      toast.success('Password reset instructions sent to your email!');
    } catch (error: any) {
      toast.error('Failed to send reset email. Please try again.');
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
          {/* Back Button */}
          <Link
            to="/login"
            className="inline-flex items-center text-[#1591DC] hover:text-[#2C5EAD] mb-6 transition-colors"
          >
            <FiArrowLeft className="mr-2" />
            Back to Login
          </Link>

          {/* Logo */}
          <div className="flex justify-center mb-8">
            <div className="w-16 h-16 rounded-full bg-gradient-to-r from-[#1591DC] to-[#4BB8FA] flex items-center justify-center shadow-lg">
              <span className="text-white font-bold text-2xl">R</span>
            </div>
          </div>

          {!emailSent ? (
            <>
              <h2 className="text-3xl font-bold text-[#2C5EAD] text-center mb-2">
                Forgot Password?
              </h2>
              <p className="text-[#1591DC] text-center mb-8">
                Enter your email and we'll send you reset instructions
              </p>

              <form onSubmit={handleSubmit} className="space-y-6">
                {/* Email */}
                <div>
                  <label className="block text-sm font-medium text-[#2C5EAD] mb-2">
                    Email Address
                  </label>
                  <div className="relative">
                    <FiMail className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#1591DC]" />
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      className="w-full pl-10 pr-4 py-3 bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg text-[#2C5EAD] placeholder-[#1591DC]/60 focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:border-transparent"
                      placeholder="Enter your email"
                      required
                    />
                  </div>
                </div>

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={isLoading}
                  className="w-full py-3 bg-gradient-to-r from-[#1591DC] to-[#4BB8FA] text-white rounded-lg font-medium hover:from-[#2C5EAD] hover:to-[#1591DC] focus:outline-none focus:ring-2 focus:ring-[#1591DC] focus:ring-offset-2 focus:ring-offset-white disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg"
                >
                  {isLoading ? 'Sending...' : 'Send Reset Link'}
                </button>
              </form>
            </>
          ) : (
            <div className="text-center">
              <div className="w-20 h-20 mx-auto mb-6 rounded-full bg-gradient-to-r from-[#1591DC] to-[#4BB8FA] flex items-center justify-center">
                <FiMail className="text-white text-3xl" />
              </div>
              
              <h2 className="text-2xl font-bold text-[#2C5EAD] mb-4">
                Check Your Email
              </h2>
              
              <p className="text-[#1591DC] mb-6">
                We've sent password reset instructions to:
              </p>
              
              <p className="text-[#2C5EAD] font-semibold mb-8">
                {email}
              </p>
              
              <div className="bg-[#C4E2F5]/30 border-2 border-[#4BB8FA] rounded-lg p-4 mb-6">
                <p className="text-sm text-[#2C5EAD]">
                  <strong>Note:</strong> This is a demo feature. In production, you would receive an actual email with a password reset link.
                </p>
              </div>
              
              <Link
                to="/login"
                className="inline-block w-full py-3 bg-gradient-to-r from-[#1591DC] to-[#4BB8FA] text-white rounded-lg font-medium hover:from-[#2C5EAD] hover:to-[#1591DC] transition-all shadow-lg"
              >
                Return to Login
              </Link>
            </div>
          )}

          {/* Additional Help */}
          {!emailSent && (
            <div className="mt-6 text-center">
              <p className="text-sm text-[#2C5EAD]">
                Remember your password?{' '}
                <Link
                  to="/login"
                  className="text-[#1591DC] hover:text-[#4BB8FA] font-medium"
                >
                  Sign in
                </Link>
              </p>
            </div>
          )}
        </div>

        {/* Footer */}
        <p className="mt-8 text-center text-[#2C5EAD] text-sm">
          © 2024 RAG System. All rights reserved.
        </p>
      </motion.div>
    </div>
  );
};

export default ForgotPassword;

// Made with Bob