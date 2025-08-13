"use client"

import { useSession, signIn, signOut } from 'next-auth/react'
import Link from 'next/link'
import { Box, Typography, Button, Container } from '@mui/material';

export default function Home() {
  const { data: session } = useSession()

  return (
    <Container component="main" maxWidth="md" sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: 'calc(100vh - 64px)', py: 4 }}>
      <Box sx={{ textAlign: 'center', mb: 5 }}>
        <Typography variant="h1" component="h1" gutterBottom>
          IR-Analyzer
        </Typography>
        <Typography variant="h5" component="p" color="text.secondary" sx={{ mb: 2 }}>
          企業の財務データを直感的に分析・比較するためのツール。
        </Typography>
        <Typography variant="body1" component="p" color="text.secondary">
          EDINET APIから取得した最新のXBRLデータを活用し、企業の健全性を可視化します。
        </Typography>
      </Box>

      <Box sx={{ mt: 4, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2 }}>
        {session ? (
          <>
            <Typography variant="body2" color="text.secondary">
              Signed in as {session.user?.email}
            </Typography>
            <Box sx={{ display: 'flex', gap: 2 }}>
              <Button variant="contained" component={Link} href="/companies" sx={{ px: 3, py: 1.5 }}>
                企業一覧へ
              </Button>
              <Button variant="outlined" onClick={() => signOut()} sx={{ px: 3, py: 1.5 }}>
                Sign Out
              </Button>
            </Box>
          </>
        ) : (
          <>
            <Typography variant="body1" color="text.secondary">
              まずはGoogleアカウントでサインインしてください。
            </Typography>
            <Button variant="contained" size="large" onClick={() => signIn('google')} sx={{ px: 4, py: 2 }}>
              Sign in with Google
            </Button>
          </>
        )}
      </Box>
    </Container>
  )
}
