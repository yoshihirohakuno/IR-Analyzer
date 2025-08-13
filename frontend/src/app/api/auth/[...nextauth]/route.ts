import NextAuth from "next-auth"
import GoogleProvider from "next-auth/providers/google"
import type { Account, Profile, User } from "next-auth"
import type { AdapterUser } from "next-auth/adapters"

export const authOptions = {
  // Configure one or more authentication providers
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID as string,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET as string,
    }),
    // ...add more providers here
  ],
  callbacks: {
    async signIn({ user, account, profile, email, credentials }: { user: User | AdapterUser, account: Account | null, profile?: Profile, email?: { verificationRequest?: boolean }, credentials?: Record<string, unknown> }) {
      if (account?.provider === "google") {
        const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/users/`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email: user.email,
            name: user.name,
          }),
        });
        if (res.ok) {
          return true
        }
        return false
      }
      return true
    },
  }
}

const handler = NextAuth(authOptions)

export { handler as GET, handler as POST }