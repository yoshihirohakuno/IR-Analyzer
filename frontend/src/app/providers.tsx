'use client';

import { SessionProvider } from "next-auth/react";
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';

const theme = createTheme({
  palette: {
    primary: {
      main: '#3B82F6', // UI仕様書のアクセントカラー
    },
    secondary: {
      main: '#60A5FA', // UI仕様書のアクセントカラーの薄い方
    },
    background: {
      default: '#F9FAFB', // UI仕様書のライトモード背景色
      paper: '#FFFFFF', // カードなどの背景色
    },
    text: {
      primary: '#111827', // UI仕様書のライトモード文字色
      secondary: '#6B7280', // 補助的な文字色
    },
  },
  typography: {
    fontFamily: ['Inter', 'Noto Sans JP', 'sans-serif'].join(','),
    h1: {
      fontSize: '2.5rem', // 40px
      fontWeight: 700,
      lineHeight: 1.2,
    },
    h2: {
      fontSize: '1.875rem', // 30px
      fontWeight: 600,
      lineHeight: 1.3,
    },
    body1: {
      fontSize: '1rem', // 16px
      lineHeight: 1.6,
    },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: '8px', // 角丸
          textTransform: 'none', // 大文字変換なし
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: '12px', // 角丸
          boxShadow: '0 4px 12px rgba(0,0,0,.05)', // シャドウ
          transition: 'transform 0.25s ease-in-out', // ホバーアニメーション
          '&:hover': {
            transform: 'scale(1.02)',
          },
        },
      },
    },
  },
});

export default function Providers({ children }: { children: React.ReactNode }) {
  return (
    <SessionProvider>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        {children}
      </ThemeProvider>
    </SessionProvider>
  );
}
