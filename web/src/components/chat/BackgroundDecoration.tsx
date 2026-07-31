export default function BackgroundDecoration() {
  return (
    <>
      <div className="absolute left-[-120px] top-[-80px] h-80 w-80 rounded-full bg-violet-300/30 blur-[120px]" />

      <div className="absolute right-[-120px] top-10 h-96 w-96 rounded-full bg-sky-300/25 blur-[140px]" />

      <div className="absolute bottom-0 left-1/3 h-72 w-72 rounded-full bg-indigo-200/20 blur-[120px]" />
    </>
  );
}