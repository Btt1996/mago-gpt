export const metadata = { title: 'MAGO GPT — Intelligence born in Carthage', description: "Tunisia's multilingual AI assistant: Derja, Arabic, French, English." };
import './globals.css';
import 'highlight.js/styles/github-dark.css';
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (<html lang="en"><body>{children}</body></html>);
}
