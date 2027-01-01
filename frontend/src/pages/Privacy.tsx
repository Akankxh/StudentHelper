const CONTACT = import.meta.env.VITE_CONTACT_EMAIL || "[add contact email]";

const SECTIONS: [string, string][] = [
  ["What we save", "Your school, city, the stream choices you and your parents told us, your confidence ratings, your scores and results, whether you saved or shared the report, the link you came from and the time."],
  ["What we don’t save", "Your first name stays in your browser. Your individual quiz answers are used to work out your result and are not stored in our database."],
  ["AI and other services", "When AI advice is on, an AI provider (Groq) receives your quiz answers, scores, stream choice, confidence rating and parent preference, without your name or school. Search services may receive topic searches to find resources. Our database is hosted by Supabase. Fonts load from Google, and hosting providers may log your IP address. Cloudflare Turnstile checks that you’re not a bot and receives your IP address and browser details. We keep a scrambled form of your IP address briefly, in Redis, to limit abuse."],
  ["Why we use it", "To give you your result, and to understand which schools use StreamHelper and how to improve it. We don’t sell it or use it for advertising."],
  ["How long we keep it", "Saved results are deleted after 12 months."],
  ["Children", "This is meant for Class 9 and 10 students. Please take it only if your parent or guardian agrees."],
];

export default function Privacy() {
  return (
    <article className="narrow panel">
      <h1 className="h3">Privacy</h1>
      {SECTIONS.map(([title, text]) => <section key={title}><h2 className="h5 mt-4">{title}</h2><p>{text}</p></section>)}
      <h2 className="h5 mt-4">Delete your data</h2>
      <p className="mb-0">Use “Delete my data” on your results page. If you’ve closed it, a parent or you can email {CONTACT} with your school, city and the date you took the quiz. We may not be able to tell which record is yours if several match.</p>
    </article>
  );
}
