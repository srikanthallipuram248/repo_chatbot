interface AuthHeaderProps {
  title: string;
  subtitle: string;
}

export default function AuthHeader({
  title,
  subtitle,
}: AuthHeaderProps) {
  return (
    <div className="mb-8">
      <h2 className="text-3xl font-bold text-gray-900">
        {title}
      </h2>

      <p className="mt-2 text-gray-500">
        {subtitle}
      </p>
    </div>
  );
}