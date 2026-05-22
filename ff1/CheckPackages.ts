import { execSync } from "child_process";
import { readFileSync } from "fs";

const packages: string[] = readFileSync("packages.txt", "utf8")
  .split("\n")
  .map((p) => p.trim())
  .filter((p) => p);

packages.forEach((pkg) => {
  try {
    require.resolve(pkg);
    console.log(`✅ ${pkg} is installed.`);
  } catch (e) {
    console.log(`🚀 Installing ${pkg}...`);
    execSync(`npm install ${pkg}`, { stdio: "inherit" });
  }
});

console.log("🎉 All required packages are installed!");
