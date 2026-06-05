package edu.local.vpclassdiagram;

import com.vp.plugin.action.VPAction;
import com.vp.plugin.action.VPActionController;

import javax.swing.JFileChooser;
import javax.swing.JOptionPane;
import java.io.File;

public class ImportSpecActionController implements VPActionController {
    @Override
    public void performAction(VPAction action) {
        JFileChooser chooser = new JFileChooser();
        chooser.setDialogTitle("Select ClassDiagramSpec JSON");
        int result = chooser.showOpenDialog(null);
        if (result != JFileChooser.APPROVE_OPTION) {
            return;
        }
        File spec = chooser.getSelectedFile();
        try {
            ClassDiagramImporter importer = new ClassDiagramImporter();
            importer.importSpec(spec, true, false);
            JOptionPane.showMessageDialog(null, "Class diagram imported successfully.");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(null, ex.getMessage(), "Import failed", JOptionPane.ERROR_MESSAGE);
        }
    }

    @Override
    public void update(VPAction action) {
        action.setEnabled(true);
    }
}

