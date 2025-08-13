export interface ComparisonData {
  [companyName: string]: {
    sales: number | null;
    operating_income: number | null;
    net_income: number | null;
    // 必要に応じて他の財務指標も追加
  };
}
