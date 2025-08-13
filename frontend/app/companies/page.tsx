
"use client";

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Box, Typography, Button, CircularProgress, Card, CardContent, List, ListItem, ListItemText, Checkbox, FormControl, InputLabel, Select, MenuItem, FormGroup, FormControlLabel } from '@mui/material';

// 会社のデータ構造を定義
interface Company {
  id: number;
  name: string;
  code: string;
  category: string;
}

export default function CompaniesPage() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string>('すべて'); // カテゴリフィルターの状態
  const [selectedCompanyIds, setSelectedCompanyIds] = useState<Set<number>>(new Set()); // 比較用に選択された企業のID
  const router = useRouter();

  useEffect(() => {
    const fetchCompanies = async () => {
      setLoading(true);
      setError(null);

      try {
        let url = 'http://localhost:8000/companies/';
        if (selectedCategory !== 'すべて') {
          url = `http://localhost:8000/companies/by_category/${selectedCategory}`;
        }

        const response = await fetch(url);
        if (!response.ok) {
          throw new Error('データの取得に失敗しました。');
        }
        const data: Company[] = await response.json();
        setCompanies(data);
      } catch (err) {
        if (err instanceof Error) {
            setError(err.message);
        } else {
            setError('不明なエラーが発生しました。');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchCompanies();
  }, [selectedCategory]);

  const handleCompanySelect = (companyId: number) => {
    setSelectedCompanyIds((prevSelected) => {
      const newSelected = new Set(prevSelected);
      if (newSelected.has(companyId)) {
        newSelected.delete(companyId);
      } else {
        newSelected.add(companyId);
      }
      return newSelected;
    });
  };

  const handleCompareClick = () => {
    if (selectedCompanyIds.size >= 2) {
      // 比較ページへ遷移
      router.push(`/companies/compare?ids=${Array.from(selectedCompanyIds).join(',')}`);
    } else {
      alert('比較するには2社以上選択してください。');
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: 'calc(100vh - 64px)' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: 'calc(100vh - 64px)', color: 'error.main' }}>
        <Typography variant="h6">エラー: {error}</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        企業一覧
      </Typography>

      {/* カテゴリフィルターのドロップダウン */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <FormControl fullWidth>
            <InputLabel id="category-filter-label">カテゴリで絞り込む</InputLabel>
            <Select
              labelId="category-filter-label"
              id="category-filter"
              value={selectedCategory}
              label="カテゴリで絞り込む"
              onChange={(e) => setSelectedCategory(e.target.value as string)}
            >
              <MenuItem value="すべて">すべて</MenuItem>
              <MenuItem value="エンタメ">エンタメ</MenuItem>
              {/* 他のカテゴリがあればここに追加 */}
            </Select>
          </FormControl>
        </CardContent>
      </Card>

      {/* 比較ボタン */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Button
            variant="contained"
            onClick={handleCompareClick}
            disabled={selectedCompanyIds.size < 2}
            sx={{ opacity: selectedCompanyIds.size >= 2 ? 1 : 0.5, cursor: selectedCompanyIds.size >= 2 ? 'pointer' : 'not-allowed' }}
          >
            選択した企業を比較 ({selectedCompanyIds.size})
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <List>
            {companies.map((company) => (
              <ListItem
                key={company.id}
                secondaryAction={
                  <Checkbox
                    edge="end"
                    checked={selectedCompanyIds.has(company.id)}
                    onChange={() => handleCompanySelect(company.id)}
                  />
                }
                disablePadding
              >
                <ListItemText
                  primary={
                    <Link href={`/companies/${company.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
                      <Typography variant="h6" component="p" sx={{ fontWeight: 'bold' }}>{company.name}</Typography>
                    </Link>
                  }
                  secondary={
                    <Typography variant="body2" color="text.secondary">EDINETコード: {company.code}</Typography>
                  }
                />
              </ListItem>
            ))}
          </List>
        </CardContent>
      </Card>
    </Box>
  );
}
