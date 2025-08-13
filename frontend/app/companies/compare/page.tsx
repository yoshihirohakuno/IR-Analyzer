"use client";

import { useState, useEffect, Suspense, useMemo } from 'react';
import { useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { ComparisonData } from '../../../types';
import { Box, Typography, Button, CircularProgress, Card, CardContent, TextField } from '@mui/material';

// 数値を億円単位にフォーマットするヘルパー関数
const formatToOkuYen = (value: number | null): string => {
  if (value === null || typeof value !== 'number') return 'N/A';
  const okuYen = value / 100_000_000;
  return `${okuYen.toLocaleString('ja-JP', { minimumFractionDigits: 1, maximumFractionDigits: 1 })}億円`;
};

const formatForChart = (value: number | null): number => {
  if (value === null || typeof value !== 'number') return 0;
  return parseFloat((value / 100_000_000).toFixed(1));
}

function CompareCompaniesContent() {
  const searchParams = useSearchParams();
  const companyIdsParam = searchParams.get('ids');

  const companyIds = useMemo(() => {
    return companyIdsParam ? companyIdsParam.split(',').map(Number) : [];
  }, [companyIdsParam]);

  const [comparisonResults, setComparisonResults] = useState<ComparisonData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [fiscalYear, setFiscalYear] = useState<number>(new Date().getFullYear() - 1); // デフォルトを前年に

  useEffect(() => {
    if (companyIds.length < 2) {
      setError('比較するには2社以上選択してください。');
      setLoading(false);
      return;
    }

    const fetchComparisonData = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch('http://localhost:8000/companies/compare_financial_data/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            company_ids: companyIds,
            fiscal_year: fiscalYear,
            period: '通期', // 「通期」に固定
          }),
        });

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({ detail: '比較データの取得に失敗しました。' }));
          throw new Error(errorData.detail || '比較データの取得に失敗しました。');
        }

        const data: ComparisonData = await response.json();
        setComparisonResults(data);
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

    fetchComparisonData();
  }, [companyIds, fiscalYear]); // periodを依存配列から削除

  const chartData = useMemo(() => {
    if (!comparisonResults) return [];
    return Object.keys(comparisonResults).map(companyName => ({
      name: companyName,
      '売上高(億円)': formatForChart(comparisonResults[companyName].sales),
      '営業利益(億円)': formatForChart(comparisonResults[companyName].operating_income),
      '純利益(億円)': formatForChart(comparisonResults[companyName].net_income),
    }));
  }, [comparisonResults]);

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
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          企業比較
        </Typography>
        <Button variant="outlined" component={Link} href="/companies">
          &larr; 企業一覧に戻る
        </Button>
      </Box>

      {/* 比較条件選択 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" component="h2" gutterBottom>比較条件</Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <TextField
              label="会計年度"
              type="number"
              value={fiscalYear}
              onChange={(e) => setFiscalYear(Number(e.target.value))}
              InputLabelProps={{
                shrink: true,
              }}
              variant="outlined"
            />
            {/* 期間選択プルダウンは削除 */}
          </Box>
        </CardContent>
      </Card>

      {/* 比較グラフ */}
      {chartData.length === 0 ? (
        <Card>
          <CardContent>
            <Typography variant="body1" color="text.secondary" align="center">
              選択された条件で表示できる比較データがありません。
            </Typography>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardContent>
            <Typography variant="h6" component="h2" gutterBottom>財務比較グラフ (単位: 億円)</Typography>
            <Box sx={{ width: '100%', height: 400 }}>
              <ResponsiveContainer>
                <BarChart
                  data={chartData}
                  margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                  <XAxis dataKey="name" />
                  <YAxis tickFormatter={(value) => `${value.toLocaleString()}`} />
                  <Tooltip
                    formatter={(value: number, name: string) => [`${value.toLocaleString()}億円`, name]}
                    cursor={{ fill: 'rgba(240, 240, 240, 0.5)' }}
                    labelStyle={{ fontWeight: 'bold' }}
                    contentStyle={{ borderRadius: '10px', border: '1px solid #ccc' }}
                  />
                  <Legend wrapperStyle={{ fontSize: '14px' }} />
                  <Bar dataKey="売上高(億円)" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="営業利益(億円)" fill="#60A5FA" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="純利益(億円)" fill="#93C5FD" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </Box>
          </CardContent>
        </Card>
      )}
    </Box>
  );
}

export default function CompareCompaniesPage() {
  return (
    <Suspense fallback={
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress />
      </Box>
    }>
      <CompareCompaniesContent />
    </Suspense>
  );
}

