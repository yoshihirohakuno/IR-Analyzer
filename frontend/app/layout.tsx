import type { Metadata } from "next"
import { Inter } from "next/font/google"
import "../src/app/globals.css"
import Providers from "../src/app/providers"
import Header from "../src/components/Header"

const inter = Inter({ subsets: ["latin"] })

export const metadata: Metadata = {
  title: "IR Analyzer",
  description: "Analyze IR information of listed companies.",
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <Providers>
          <Header />
          <main>{children}</main>
        </Providers>
      </body>
    </html>
  )
}
