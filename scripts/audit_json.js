const fs = require('fs');
const path = require('path');

const resultadosDir = path.join(__dirname, '../resultados');
const dirs = fs.readdirSync(resultadosDir).filter(f => fs.statSync(path.join(resultadosDir, f)).isDirectory());

let totalJSONs = 0;
let manifest = {};

dirs.forEach(dir => {
    const dirPath = path.join(resultadosDir, dir);
    let count = 0;
    
    // Some folders might have subfolders (like model names)
    function countFiles(dirPathToScan) {
        let localCount = 0;
        const files = fs.readdirSync(dirPathToScan);
        files.forEach(file => {
            const filePath = path.join(dirPathToScan, file);
            if (fs.statSync(filePath).isDirectory()) {
                localCount += countFiles(filePath);
            } else if (file.endsWith('.json')) {
                localCount++;
            }
        });
        return localCount;
    }
    
    count = countFiles(dirPath);
    manifest[dir] = count;
    totalJSONs += count;
});

console.log("=== MANIFIESTO DE ARCHIVOS JSON (AUDITORÍA FASE 1) ===");
for (const [dir, count] of Object.entries(manifest)) {
    console.log(`${dir.padEnd(40)} : ${count} archivos JSON`);
}
console.log("-".repeat(60));
console.log(`TOTAL GENERAL: ${totalJSONs} archivos JSON`);
console.log("------------------------------------------------------------");
