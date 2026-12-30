import "@fontsource-variable/manrope";
import "@fontsource-variable/source-serif-4";
import "./style.css";
import type { Metadata } from "next";
export const metadata: Metadata = {
  title: "COVID-19 Atlas · Kartik Gore",
  description:
    "Explore how population changes rankings of reported COVID-19 deaths.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
