"use client";

import { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { ResponsiveContainer, LineChart, CartesianGrid, XAxis, YAxis, Tooltip, Legend, Line } from 'recharts';
import { Box, Typography, Button, CircularProgress, Card, CardContent, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from '@mui/material';

interface FinancialReport {
  id: number;
  company_id: number;
  report_type: string;
  fiscal_year: number;
  period: string;
  report_date: string;
  sales: number | null;
  operating_income: number | null;
  net_income: number | null;
  total_assets: number | null;
  total_liabilities: number | null;
  total_equity: number | null;
  ordinary_income: number | null;
  profit_before_tax: number | null;
  cf_operating: number | null;
  cf_investing: number | null;
  cf_financing: number | null;
  pdf_url: string;
}

interface FinancialTrendData {
  fiscal_year: number;
  period: string;
  sales: number | null;
  operating_income: number | null;
  net_income: number | null;
}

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

export default function CompanyDetailPage() {
  const params = useParams();
  const companyId = params.company_id;
  const [reports, setReports] = useState<FinancialReport[]>([]);
  const [financialTrendsData, setFinancialTrendsData] = useState<FinancialTrendData[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [companyName, setCompanyName] = useState<string>('');

  useEffect(() => {
    if (!companyId) return;

    const fetchCompanyAndReports = async () => {
      try {
        // Fetch company name
        const companyResponse = await fetch(`http://localhost:8000/companies/${companyId}`);
        if (!companyResponse.ok) {
          throw new Error('企業情報の取得に失敗しました。');
        }
        const companyData = await companyResponse.json();
        setCompanyName(companyData.name);

        // Fetch financial reports
        const reportsResponse = await fetch(`http://localhost:8000/companies/${companyId}/financial_reports/`);
        if (!reportsResponse.ok) {
          throw new Error('財務データの取得に失敗しました。');
        }
        const reportsData: FinancialReport[] = await reportsResponse.json();
        setReports(reportsData);

        // Fetch financial trends data for charts
        const trendsResponse = await fetch(`http://localhost:8000/companies/${companyId}/financial_trends/`);
        if (!trendsResponse.ok) {
          throw new Error('財務トレンドデータの取得に失敗しました。');
        }
        const trendsData: FinancialTrendData[] = await trendsResponse.json();
        setFinancialTrendsData(trendsData);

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

    fetchCompanyAndReports();
  }, [companyId]);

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
          {companyName}の財務データ
        </Typography>
        <Button variant="outlined" component={Link} href="/companies">
          &larr; 企業一覧に戻る
        </Button>
      </Box>

      {/* 財務トレンドグラフ */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" component="h2" gutterBottom>財務トレンド</Typography>
          {financialTrendsData.length === 0 ? (
            <Typography variant="body1" color="text.secondary">グラフ表示用の財務トレンドデータがありません。</Typography>
          ) : (
            <Box sx={{ width: '100%', height: 300 }}>
              <ResponsiveContainer>
                <LineChart
                  data={financialTrendsData.map(d => ({
                    ...d,
                    sales: formatForChart(d.sales),
                    operating_income: formatForChart(d.operating_income),
                    net_income: formatForChart(d.net_income),
                  }))}
                  margin={{
                    top: 5,
                    right: 30,
                    left: 20,
                    bottom: 5,
                  }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                  <XAxis dataKey="fiscal_year" />
                  <YAxis tickFormatter={(value) => `${value.toLocaleString()}`} />
                  <Tooltip formatter={(value: number, name: string) => [`${value.toLocaleString()}億円`, name]} />
                  <Legend />
                  <Line type="monotone" dataKey="sales" stroke="#3B82F6" name="売上高(億円)" strokeWidth={2} />
                  <Line type="monotone" dataKey="operating_income" stroke="#60A5FA" name="営業利益(億円)" strokeWidth={2} />
                  <Line type="monotone" dataKey="net_income" stroke="#93C5FD" name="純利益(億円)" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </Box>
          )}
        </CardContent>
      </Card>

      {/* 財務データテーブル */}
      <Card>
        <CardContent>
          <Typography variant="h6" component="h2" gutterBottom>詳細データ</Typography>
          {reports.length === 0 ? (
            <Typography variant="body1" color="text.secondary">この企業の財務データはありません。</Typography>
          ) : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>会計年度</TableCell>
                    <TableCell>期間</TableCell>
                    <TableCell>売上高</TableCell>
                    <TableCell>営業利益</TableCell>
                    <TableCell>純利益</TableCell>
                    <TableCell>PDF</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {reports.map((report) => (
                    <TableRow key={report.id}>
                      <TableCell>{report.fiscal_year}</TableCell>
                      <TableCell>{report.period}</TableCell>
                      <TableCell>{formatToOkuYen(report.sales)}</TableCell>
                      <TableCell>{formatToOkuYen(report.operating_income)}</TableCell>
                      <TableCell>{formatToOkuYen(report.net_income)}</TableCell>
                      <TableCell>
                        {report.pdf_url && (
                          <Button component="a" href={report.pdf_url} target="_blank" rel="noopener noreferrer" variant="text" size="small">
                            PDF
                          </Button>
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}
