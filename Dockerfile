# 使用するベースイメージを指定（安定したスリムなPython 3.11）
FROM python:3.11-slim

# アプリケーションコードを格納するコンテナ内のディレクトリを作成
WORKDIR /app

# 依存関係リスト（requirements.txt）をコピー
# これにより、依存関係の変更がない限り、下の層（layer）のキャッシュが使え、ビルドが高速化する
COPY requirements.txt .

# 依存関係にあるライブラリを一括インストール
# --no-cache-dir はイメージサイズを小さく保つためのオプション
RUN pip install --no-cache-dir -r requirements.txt

# その他のすべてのアプリケーションコードをコピー
# 今回の場合、src/main.py やその他のファイルがコピーされる
COPY . .

# Cloud Runがリッスンする標準ポートを環境変数として定義
# Cloud Runは自動的にこのポートにトラフィックを転送する
ENV PORT 8080

# コンテナが起動したときに実行するコマンドを定義
# この例では、src/main.pyを実行するように指定しています
CMD ["python", "src/main.py"]