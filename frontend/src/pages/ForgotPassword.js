import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { authAPI } from '../lib/api';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import { Mail, ArrowLeft } from 'lucide-react';
import { toast } from 'sonner';

const ForgotPassword = () => {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [resetToken, setResetToken] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await authAPI.forgotPassword(email);
      setResetToken(response.data.token);
      toast.success('Reset token generated! (In production, this would be emailed)');
    } catch (error) {
      toast.error('Failed to generate reset token');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center gradient-burgundy p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2" style={{ fontFamily: 'Playfair Display, serif' }}>
            AMBER
          </h1>
          <p className="text-sm text-white/70 tracking-widest">DEVELOPMENTS</p>
        </div>

        <div className="bg-white/10 backdrop-blur-md rounded-2xl p-8 border border-white/20">
          <div className="text-center mb-8">
            <h2 className="text-2xl font-semibold text-white mb-2">Forgot Password</h2>
            <p className="text-white/70">Enter your email to receive a password reset link</p>
          </div>

          {!resetToken ? (
            <form onSubmit={handleSubmit} className="space-y-5">
              <div>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 -translate-y-1/2 text-white/50" size={20} />
                  <Input
                    type="email"
                    placeholder="Enter your email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    data-testid="forgot-password-email-input"
                    className="pl-11 bg-white/20 border-white/30 text-white placeholder:text-white/50 focus:border-white/50"
                  />
                </div>
              </div>

              <Button
                type="submit"
                disabled={loading}
                data-testid="forgot-password-submit-button"
                className="w-full bg-white text-[#8B1538] hover:bg-white/90 font-semibold py-3"
              >
                {loading ? 'Sending...' : 'Send Reset Link'}
              </Button>
            </form>
          ) : (
            <div className="space-y-4">
              <div className="bg-emerald-500/20 border border-emerald-300/30 rounded-lg p-4">
                <p className="text-white text-sm mb-2">Reset token generated:</p>
                <code className="text-xs text-[#D4AF37] break-all">{resetToken}</code>
              </div>
              <Link to={`/reset-password?token=${resetToken}`}>
                <Button className="w-full bg-white text-[#8B1538] hover:bg-white/90 font-semibold py-3">
                  Reset Password
                </Button>
              </Link>
            </div>
          )}

          <Link
            to="/login"
            className="mt-6 flex items-center justify-center gap-2 text-sm text-[#D4AF37] hover:text-[#E5C158] transition-colors"
            data-testid="back-to-login-link"
          >
            <ArrowLeft size={16} />
            Back to Login
          </Link>
        </div>
      </div>
    </div>
  );
};

export default ForgotPassword;
