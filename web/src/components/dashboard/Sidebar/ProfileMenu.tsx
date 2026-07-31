import {
  User,
  Settings,
  Lock,
  Moon,
  LogOut,
  ChevronRight,
} from "lucide-react";

interface ProfileMenuProps {
  open: boolean;
  onClose: () => void;
}

export default function ProfileMenu({
  open,
  onClose,
}: ProfileMenuProps) {
  if (!open) return null;

  return (
    <>
      {/* Overlay */}

      <div
        className="fixed inset-0 z-40"
        onClick={onClose}
      />

      {/* Popup */}

      <div
        className="
        absolute
        bottom-24
        left-5
        z-50
        w-72
        rounded-3xl
        border
        border-gray-200
        bg-white
        shadow-2xl
        animate-in
        fade-in
        zoom-in-95
        duration-200
        "
      >

        {/* User */}

        <div className="border-b border-gray-100 p-5">

          <div className="flex items-center gap-4">

            <img
              src="https://i.pravatar.cc/150?img=12"
              alt="profile"
              className="h-14 w-14 rounded-full"
            />

            <div>

              <h3 className="font-semibold text-slate-900">
                Srikanth
              </h3>

              <p className="text-sm text-gray-500">
                Administrator
              </p>

            </div>

          </div>

        </div>

        {/* Menu */}

        <div className="p-2">

          <MenuItem
            icon={<User size={18} />}
            title="My Profile"
          />

          <MenuItem
            icon={<Settings size={18} />}
            title="Settings"
          />

          <MenuItem
            icon={<Lock size={18} />}
            title="Change Password"
          />

          <MenuItem
            icon={<Moon size={18} />}
            title="Dark Mode"
          />

        </div>

        <div className="border-t border-gray-100 p-2">

          <button
            className="
            flex
            w-full
            items-center
            gap-3
            rounded-xl
            px-4
            py-3
            text-red-600
            transition
            hover:bg-red-50
            "
          >

            <LogOut size={18} />

            Logout

          </button>

        </div>

      </div>
    </>
  );
}

interface MenuItemProps {
  icon: React.ReactNode;
  title: string;
}

function MenuItem({
  icon,
  title,
}: MenuItemProps) {
  return (
    <button
      className="
      flex
      w-full
      items-center
      justify-between
      rounded-xl
      px-4
      py-3
      text-slate-700
      transition
      hover:bg-gray-100
      "
    >

      <div className="flex items-center gap-3">

        {icon}

        <span>{title}</span>

      </div>

      <ChevronRight size={16} />

    </button>
  );
}