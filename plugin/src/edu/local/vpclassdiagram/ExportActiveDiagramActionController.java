package edu.local.vpclassdiagram;

import com.vp.plugin.action.VPAction;
import com.vp.plugin.action.VPActionController;

import javax.swing.JFileChooser;
import javax.swing.JOptionPane;
import java.io.File;

public class ExportActiveDiagramActionController implements VPActionController {
    @Override
    public void performAction(VPAction action) {
        File target = chooseTarget("Export active Class Diagram JSON");
        if (target == null) {
            return;
        }
        try {
            ClassDiagramExporter exporter = new ClassDiagramExporter();
            exporter.export(target, "active", "");
            JOptionPane.showMessageDialog(null, "Active class diagram exported successfully.");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(null, ex.getMessage(), "Export failed", JOptionPane.ERROR_MESSAGE);
        }
    }

    @Override
    public void update(VPAction action) {
        action.setEnabled(true);
    }

    private File chooseTarget(String title) {
        JFileChooser chooser = new JFileChooser();
        chooser.setDialogTitle(title);
        chooser.setSelectedFile(new File("visual-paradigm-class-diagram-export.json"));
        int result = chooser.showSaveDialog(null);
        if (result != JFileChooser.APPROVE_OPTION) {
            return null;
        }
        return chooser.getSelectedFile();
    }
}
