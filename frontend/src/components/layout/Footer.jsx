import { Zap } from 'lucide-react';
import { Link } from 'react-router-dom';
import Container from './Container';

export default function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="border-t border-[#E2E8F0] bg-[#0F172A] text-slate-300">
      <Container className="py-12">
        <div className="grid grid-cols-1 gap-8 sm:grid-cols-2 lg:grid-cols-4">
          <div className="sm:col-span-2 lg:col-span-1">
            <Link to="/" className="inline-flex items-center gap-2.5 text-white">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#2563EB] text-white">
                <Zap className="h-4 w-4" aria-hidden="true" />
              </span>
              <span className="text-base font-bold tracking-tight">
                EV Auto Marketplace
              </span>
            </Link>
            <p className="mt-3 text-sm leading-relaxed text-slate-400">
              Dedicated single-dealer electric vehicle marketplace offering
              verified zero-emission vehicles with transparent online ordering.
            </p>
          </div>

          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-white">
              Marketplace
            </h2>
            <ul className="mt-3 space-y-2 text-sm">
              <li>
                <Link to="/vehicles" className="hover:text-white transition-colors">
                  Electric Vehicles
                </Link>
              </li>
              <li>
                <Link to="/brands" className="hover:text-white transition-colors">
                  EV Brands
                </Link>
              </li>
              <li>
                <Link to="/about" className="hover:text-white transition-colors">
                  About Us
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-white">
              Customer
            </h2>
            <ul className="mt-3 space-y-2 text-sm">
              <li>
                <Link to="/login" className="hover:text-white transition-colors">
                  Login
                </Link>
              </li>
              <li>
                <Link to="/register" className="hover:text-white transition-colors">
                  Create Account
                </Link>
              </li>
              <li>
                <Link to="/contact" className="hover:text-white transition-colors">
                  Contact Dealership
                </Link>
              </li>
            </ul>
          </div>

          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-white">
              Dealership Support
            </h2>
            <p className="mt-3 text-sm text-slate-400">
              Need assistance with an EV reservation or online order? Visit our{' '}
              <Link to="/contact" className="text-[#06B6D4] hover:underline">
                Contact page
              </Link>
              .
            </p>
          </div>
        </div>

        <div className="mt-10 border-t border-slate-800 pt-6 text-center text-xs text-slate-400 sm:flex sm:items-center sm:justify-between sm:text-left">
          <p>&copy; {currentYear} EV Auto Marketplace. All rights reserved.</p>
          <p className="mt-2 sm:mt-0">100% Electric Vehicles Only</p>
        </div>
      </Container>
    </footer>
  );
}
