# アプリケーションの目的
上場企業のIR情報を収集・整理し、財務データのグラフ化、決算内容の要約、今後の展望に関する示唆を提供することで、投資判断や企業研究を支援するWebアプリケーション。

# ターゲットユーザー
個人投資家、企業研究者、ビジネスアナリスト

# コア機能の要件
## ユーザー認証
- Googleアカウントを利用したログイン/サインアップ機能の実装。
- ログイン状態の保持。

## IR情報スクレイピング
- 情報源: EDINET API
- 対象企業: バンダイナムコホールディングス、タカラトミー、サンリオ。
- 対象情報: 決算短信、有価証券報告書。
- 取得データ: 主要財務数値（売上高、営業利益、経常利益、純利益、ROE、ROAなど）、セグメント情報、事業内容、今後の見通しなど。
- 取得範囲: 過去3年分の情報を遡って取得。
- 自動更新機能（定期実行）。

## データ表示・検索
- 企業名/証券コードによる検索。
- 選択した企業のIR情報を時系列で表示。
- 取得データの詳細表示（テキスト、PDFリンク）。
- カテゴリ（現状は「エンタメ」）による絞り込み。

## 経営情報分析・示唆
- グラフ表示: 主要財務数値の時系列推移、複数企業の比較グラフ、比率データのグラフ化。
- 要約機能: IR情報の主要ポイント自動要約。
- 展望示唆: 過去データに基づく将来予測、リスク・成長要因の示唆。
- 注意: 投資助言ではない旨の免責事項を明記すること。

# 技術スタックの提案（希望）
- **フロントエンド**: React (TypeScript) + Next.js (SSR/SSG利用)
  - **UIフレームワーク**: Material-UI (MUI) を採用 (Tailwind CSSでの問題発生のため切り替え)
  - **CSSフレームワーク**: Tailwind CSS (Next.js v15/Tailwind CSS v4での互換性問題により断念、v14/v3へのダウングレードも試みるも解決せず)

# 開発プロセス
1.  **プロジェクトの初期設定**:
    - Next.jsプロジェクトの作成と基本構成。(完了)
    - FastAPIプロジェクトの作成と基本構成。(完了)
    - PostgreSQLデータベースの設定スクリプトまたはORM（SQLAlchemy）の初期設定。(完了)
    - 必要な環境変数（例: データベース接続情報、APIキーなど）の設定方法。(完了)
2.  **認証機能の実装**:
    - NextAuth.js (または適切なライブラリ) を利用したGoogle OAuth 2.0認証のセットアップ。(完了)
    - フロントエンドでのログイン/ログアウトUIの実装。(完了)
    - バックエンドでのユーザー情報管理（初回ログイン時のDB登録など）。(完了)
3.  **スクレイピング機能のプロトタイプ実装**:
    - まずはバンダイナムコホールディングスを対象に、直近の決算短信から「売上高」「営業利益」「純利益」の3項目をスクレイピングするPythonスクリプトの作成。(完了)
    - スクレイピングしたデータをPostgreSQLに保存するスキーマとORMモデルの定義。(完了)
    - 手動でスクリプトを実行し、データが正しく保存されることを確認。(完了、デバッグを経て安定版に)
4.  **スクレイピング機能の拡張**: (完了)
    - 対象企業（タカラトミー、サンリオ）の追加。
    - 過去3年分のデータ取得ロジックの実装。
    - より詳細な財務数値、セグメント情報などの取得項目追加。
    - エラーハンドリング、リトライメカニズムの実装。
    - 定期実行（cronジョブやクラウドのスケジュール機能）の設定提案。
5.  **データ表示機能の実装**: (進行中)
    - バックエンドAPIの準備 (完了)
    - Next.jsでの企業一覧表示ページの実装（認証後のみアクセス可能）。(完了)
    - 企業ごとの詳細ページの実装。(完了)
    - スクレイピングした財務データのテーブル表示。(完了)
    - 簡易的なカテゴリフィルター（「エンタメ」）。(完了)
    - **UI/CSSの刷新**: 
        - **初期課題**: Tailwind CSSが正しく機能しない問題が発生。Next.js v15とTailwind CSS v4の互換性、React v19との競合、ESLint v9との競合、`next.config.ts` の形式問題など、複数の依存関係の競合が判明。
        - **解決アプローチ**: 
            1.  **Next.js/React/ESLintのバージョンダウングレード**: 
                -   `next`: `15.4.5` -> `^14.2.5`
                -   `react`, `react-dom`: `19.1.0` -> `^18.2.0`
                -   `@types/react`, `@types/react-dom`: `^19` -> `^18`
                -   `eslint`: `^9` -> `^8.57.0`
                -   `autoprefixer`, `postcss`, `tailwindcss` もバージョン調整 (`tailwindcss`: `^4.1.11` -> `^3.4.4`, `@tailwindcss/postcss` は削除)。
                -   `next.config.ts` を `next.config.js` にリネームし、内容をJavaScript形式に変換。
                -   `postcss.config.js` をTailwind CSS v3形式に修正。
                -   **結果**: これらのダウングレードと設定修正を行うも、Tailwind CSSは機能せず。環境固有の問題またはNext.js/Tailwind CSSの深い互換性問題と判断し、Tailwind CSSの利用を断念。
            2.  **Material-UI (MUI) への切り替え**: 
                -   `@mui/material`, `@emotion/react`, `@emotion/styled` をインストール。
                -   `app/layout.tsx` からMUIテーマ関連のコードを `src/app/providers.tsx` へ移動し、`src/app/providers.tsx` をクライアントコンポーネントとしてマーク。
                -   `next.config.js` に `transpilePackages: ['@mui/material', '@emotion/react', '@emotion/styled']` を追加。
                -   `src/app/globals.css` からTailwind CSS関連の記述を削除し、基本的なグローバルスタイルを記述。
                -   **結果**: MUIのCSSも適用されない問題が発生。Next.js 14とMUIの互換性問題、または環境固有の深い問題と判断。
            3.  **最終アプローチ**: MUIコンポーネントを積極的に使用し、MUIでカバーできない部分や基本的なレイアウトは、通常のCSS (`src/app/globals.css`) に直接スタイルを記述する方針で進行中。
        - **UI修正内容**: 
            -   **トップページ (`app/page.tsx`)**: MUIコンポーネント (`Container`, `Box`, `Typography`, `Button`) で再構築。モダンなヒーローセクションデザイン。
            -   **共通ヘッダー (`src/components/Header.tsx`)**: MUIコンポーネント (`AppBar`, `Toolbar`, `Typography`, `Button`) で再構築。`lucide-react` を使用したアイコン（`BarChart3`, `LogIn`, `LogOut`, `User`）を導入。ログイン/ログアウトボタンをヘッダーに集約。
            -   **企業一覧ページ (`app/companies/page.tsx`)**: MUIコンポーネント (`Box`, `Typography`, `Button`, `CircularProgress`, `Card`, `CardContent`, `List`, `ListItem`, `Checkbox`, `Select`, `MenuItem`) で再構築。比較ボタンの枠線削除。
            -   **企業比較ページ (`app/companies/compare/page.tsx`)**: MUIコンポーネント (`Box`, `Typography`, `Button`, `CircularProgress`, `Card`, `CardContent`, `TextField`) で再構築。期間プルダウン削除、数値の億円単位での丸め (`formatToOkuYen` 関数導入)。
            -   **企業詳細ページ (`app/companies/[company_id]/page.tsx`)**: MUIコンポーネント (`Box`, `Typography`, `Button`, `CircularProgress`, `Card`, `CardContent`, `Table`, `TableContainer`, `TableHead`, `TableRow`, `TableCell`, `TableBody`) で再構築。数値の億円単位での丸め (`formatToOkuYen` 関数導入)。

6.  **グラフ表示機能の実装**:
    - Recharts/Chart.jsを利用した財務数値の時系列推移グラフ（売上高、営業利益、純利益）の表示。
    - 複数企業選択時の比較グラフの実装。
7.  **要約・示唆機能のプロトタイプ実装**:
    - Gemini API（またはOpenAI API）を利用したIR情報のテキスト要約機能の概念実証。
    - 財務データと要約を組み合わせた「今後の展望示唆」のシンプルなロジック提案。
    - （AI利用コストへの注意喚起と、小規模から始める旨の助言）
8.  **デプロイメントのガイド**:
    - フロントエンド (Next.js) のVercelへのデプロイ手順。
    - バックエンド (FastAPI/Django) のRender/AWS/GCPへのデプロイ手順。
    - 環境変数、データベース接続、CI/CDに関する助言。

# Gemini CLIへの指示
上記要件に基づき、各開発ステップで必要なコードスニペット、設定ファイル、コマンド、考えられる実装上の課題とその解決策、技術的な選択肢の比較などを具体的に提案してください。