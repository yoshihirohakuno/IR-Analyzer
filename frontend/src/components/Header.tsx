'use client'

import Link from 'next/link'
import { useSession, signIn, signOut } from 'next-auth/react'
import { AppBar, Toolbar, Typography, Button, Box, IconButton } from '@mui/material'
import { BarChart3, LogIn, LogOut, User } from 'lucide-react'

export default function Header() {
  const { data: session, status } = useSession()

  return (
    <AppBar position="sticky" elevation={1} sx={{ bgcolor: 'background.paper', backdropFilter: 'blur(8px)' }}>
      <Toolbar sx={{ justifyContent: 'space-between', px: { xs: 2, sm: 3, lg: 4 } }}>
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          <Button component={Link} href="/" sx={{ textTransform: 'none', color: 'text.primary', '&:hover': { bgcolor: 'transparent' } }}>
            <BarChart3 size={24} color="#3B82F6" style={{ marginRight: 8 }} />
            <Typography variant="h6" component="div" sx={{ fontWeight: 'bold' }}>
              IR-Analyzer
            </Typography>
          </Button>
        </Box>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          {status === 'loading' ? (
            <Box sx={{ width: 96, height: 32, bgcolor: 'grey.300', borderRadius: 1, animation: 'pulse 1.5s infinite' }} />
          ) : session ? (
            <>
              <Button
                component={Link}
                href="/companies"
                color="inherit"
                sx={{ display: { xs: 'none', sm: 'flex' }, alignItems: 'center', gap: 1 }}
              >
                <User size={18} />
                企業一覧
              </Button>
              <Button
                onClick={() => signOut()}
                color="inherit"
                sx={{ alignItems: 'center', gap: 1 }}
              >
                <LogOut size={18} />
                Sign Out
              </Button>
            </>
          ) : (
            <Button
              onClick={() => signIn('google')}
              color="inherit"
              sx={{ alignItems: 'center', gap: 1 }}
            >
              <LogIn size={18} />
              Sign In
            </Button>
          )}
        </Box>
      </Toolbar>
    </AppBar>
  )
}
