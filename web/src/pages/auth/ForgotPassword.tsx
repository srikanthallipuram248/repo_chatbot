import { Link } from "react-router-dom";

import AuthCard from "../../components/auth/AuthCard";
import AuthHeader from "../../components/auth/AuthHeader";
import Logo from "../../components/auth/Logo";

import Button from "../../components/ui/button";
import Input from "../../components/ui/input";

export default function ForgotPassword() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-violet-700 via-indigo-600 to-purple-700">

      <div className="mx-auto flex min-h-screen max-w-7xl items-center justify-between px-8">

        {/* Left Section */}

        <div className="hidden w-1/2 text-white lg:flex lg:flex-col lg:justify-center">

          <Logo />

          <h1 className="mt-16 text-6xl font-bold leading-tight">
            Forgot Your
            <br />
            Password?
          </h1>

          <p className="mt-6 max-w-lg text-lg text-violet-100">
            No worries! Enter your registered email
            address and we'll send you a secure password
            reset link.
          </p>

          <div className="mt-12 space-y-4">

            <div className="flex items-center gap-3">
              <div className="h-3 w-3 rounded-full bg-green-400"></div>
              <span>Secure Password Recovery</span>
            </div>

            <div className="flex items-center gap-3">
              <div className="h-3 w-3 rounded-full bg-green-400"></div>
              <span>Fast Email Verification</span>
            </div>

            <div className="flex items-center gap-3">
              <div className="h-3 w-3 rounded-full bg-green-400"></div>
              <span>Enterprise Security</span>
            </div>

          </div>

        </div>

        {/* Right Section */}

        <AuthCard>

          <AuthHeader
            title="Reset Password 🔐"
            subtitle="Enter your email to receive a reset link"
          />

          <form className="space-y-5">

            <Input
              label="Email Address"
              type="email"
              placeholder="john@example.com"
            />

            <Button fullWidth>
              Send Reset Link
            </Button>

          </form>

          <div className="mt-8 text-center">

            <Link
              to="/login"
              className="font-semibold text-violet-600 hover:underline"
            >
              ← Back to Login
            </Link>

          </div>

        </AuthCard>

      </div>

    </div>
  );
}