// Export compact, machine-readable static-analysis evidence from the current Ghidra program.
// Run by analyzeHeadless as a postScript. This script never executes the analysed program.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.Data;
import ghidra.program.model.listing.DataIterator;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.symbol.SymbolIterator;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;

public class RaxExport extends GhidraScript {
    private String csv(String value) {
        if (value == null) return "";
        return "\"" + value.replace("\"", "\"\"").replace("\r", " ").replace("\n", " ") + "\"";
    }

    private BufferedWriter writer(File file) throws Exception {
        return new BufferedWriter(new OutputStreamWriter(new FileOutputStream(file), StandardCharsets.UTF_8));
    }

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1) throw new IllegalArgumentException("Output directory argument is required");
        File out = new File(args[0]);
        if (!out.exists() && !out.mkdirs()) throw new IllegalStateException("Cannot create output directory: " + out);
        int functionCount = 0;
        try (BufferedWriter w = writer(new File(out, "functions.csv"))) {
            w.write("name,address,body_bytes,is_thunk,is_external\n");
            FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
            while (it.hasNext()) {
                monitor.checkCancelled();
                Function f = it.next();
                w.write(csv(f.getName()) + "," + csv(f.getEntryPoint().toString()) + "," +
                    f.getBody().getNumAddresses() + "," + f.isThunk() + "," + f.isExternal() + "\n");
                functionCount++;
            }
        }
        int symbolCount = 0;
        try (BufferedWriter w = writer(new File(out, "symbols.csv"))) {
            w.write("name,address,type,source\n");
            SymbolIterator it = currentProgram.getSymbolTable().getAllSymbols(true);
            while (it.hasNext()) {
                monitor.checkCancelled();
                Symbol s = it.next();
                w.write(csv(s.getName()) + "," + csv(s.getAddress().toString()) + "," +
                    csv(s.getSymbolType().toString()) + "," + csv(s.getSource().toString()) + "\n");
                symbolCount++;
            }
        }
        int stringCount = 0;
        try (BufferedWriter w = writer(new File(out, "strings.csv"))) {
            w.write("address,value\n");
            DataIterator it = currentProgram.getListing().getDefinedData(true);
            while (it.hasNext()) {
                monitor.checkCancelled();
                Data d = it.next();
                if (d.hasStringValue()) {
                    Object value = d.getValue();
                    if (value != null) {
                        w.write(csv(d.getAddress().toString()) + "," + csv(String.valueOf(value)) + "\n");
                        stringCount++;
                    }
                }
            }
        }
        println("RAX_EXPORT functions=" + functionCount + " symbols=" + symbolCount + " strings=" + stringCount);
    }
}
