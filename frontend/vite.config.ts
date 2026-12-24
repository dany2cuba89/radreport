import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";
import { readFileSync, writeFileSync, readdirSync, statSync } from "fs";
import { join } from "path";
import JavaScriptObfuscator from "javascript-obfuscator";

// Read version from root VERSION file
const version = readFileSync(join(__dirname, "..", "VERSION"), "utf-8").trim();

function obfuscatePlugin() {
  return {
    name: "obfuscate",
    apply: "build" as const,
    async closeBundle() {
      const distDir = join(process.cwd(), "dist");
      const assetsDir = join(distDir, "assets");

      function obfuscateFile(filePath: string) {
        const code = readFileSync(filePath, "utf-8");
        const obfuscationResult = JavaScriptObfuscator.obfuscate(code, {
          compact: true,
          controlFlowFlattening: true,
          controlFlowFlatteningThreshold: 0.75,
          deadCodeInjection: true,
          deadCodeInjectionThreshold: 0.4,
          debugProtection: true,
          debugProtectionInterval: 4000,
          disableConsoleOutput: true,
          identifierNamesGenerator: "hexadecimal",
          log: false,
          numbersToExpressions: true,
          renameGlobals: false,
          selfDefending: true,
          simplify: true,
          splitStrings: true,
          splitStringsChunkLength: 10,
          stringArray: true,
          stringArrayEncoding: ["rc4"],
          stringArrayThreshold: 0.75,
          transformObjectKeys: true,
          unicodeEscapeSequence: false,
        });
        writeFileSync(filePath, obfuscationResult.getObfuscatedCode());
      }

      function processDirectory(dir: string) {
        const files = readdirSync(dir);
        for (const file of files) {
          const fullPath = join(dir, file);
          const stat = statSync(fullPath);
          if (stat.isDirectory()) {
            processDirectory(fullPath);
          } else if (file.endsWith(".js") && !file.endsWith(".map")) {
            console.log(`🔒 Obfuscating: ${file}`);
            obfuscateFile(fullPath);
          }
        }
      }

      if (statSync(assetsDir, { throwIfNoEntry: false })?.isDirectory()) {
        processDirectory(assetsDir);
        console.log("✅ JavaScript obfuscation complete");
      }
    },
  };
}

export default defineConfig({
  plugins: [react(), obfuscatePlugin()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    host: "0.0.0.0",
    port: 3000,
    strictPort: true,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        secure: false,
      },
      "/health": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        secure: false,
      },
    },
  },
  build: {
    outDir: "dist",
    sourcemap: false,
    minify: "terser",
    terserOptions: {
      compress: {
        drop_console: true,
        drop_debugger: true,
        pure_funcs: ["console.log", "console.info", "console.debug", "console.warn"],
      },
      mangle: true,
      format: {
        comments: false,
      },
    },
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ["react", "react-dom", "react-router-dom"],
          query: ["@tanstack/react-query"],
          ui: ["lucide-react", "sonner"],
          forms: ["react-hook-form", "@hookform/resolvers/zod", "zod"],
          utils: ["axios", "date-fns", "clsx", "tailwind-merge", "zustand"],
        },
      },
    },
  },
  define: {
    "import.meta.env.VITE_APP_VERSION": JSON.stringify(version),
  },
});