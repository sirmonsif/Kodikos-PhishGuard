export default function PageTitle({ eyebrow, before, accent, after }) {
  return (
    <header className="title">
      <p>{eyebrow}</p>
      <h1>{before} <em>{accent}</em> {after}</h1>
    </header>
  );
}
