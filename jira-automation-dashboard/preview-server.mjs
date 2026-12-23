import http from "node:http";
import { readFile } from "node:fs/promises";
import path from "node:path";

const host = "127.0.0.1";
const port = Number(process.env.PORT || 4173);
const filePath = path.resolve("static/dashboard/index.html");

const server = http.createServer(async (_request, response) => {
  try {
    const html = await readFile(filePath);
    response.writeHead(200, {
      "content-type": "text/html; charset=utf-8",
      "cache-control": "no-store"
    });
    response.end(html);
  } catch (error) {
    response.writeHead(500, { "content-type": "text/plain; charset=utf-8" });
    response.end(error instanceof Error ? error.message : "Preview unavailable");
  }
});

server.listen(port, host, () => {
  console.log(`Preview available at http://${host}:${port}`);
});
