package edu.local.vpclassdiagram;

import com.vp.plugin.ApplicationManager;
import com.vp.plugin.DiagramManager;
import com.vp.plugin.ProjectManager;
import com.vp.plugin.diagram.ICompartmentColorModel;
import com.vp.plugin.diagram.IDiagramElement;
import com.vp.plugin.diagram.IDiagramUIModel;
import com.vp.plugin.diagram.connector.IAssociationUIModel;
import com.vp.plugin.diagram.format.IShapeUIModelFillColor;
import com.vp.plugin.diagram.shape.IClassUIModel;
import com.vp.plugin.model.IModelElement;
import com.vp.plugin.model.IProject;

import java.awt.Color;
import java.io.File;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class ClassDiagramExporter {
    public void export(File output, String scope, String diagramName) throws Exception {
        MiniJsonWriter.write(output, exportAsMap(scope, diagramName));
    }

    public Map<String, Object> exportAsMap(String scope, String diagramName) {
        ApplicationManager app = ApplicationManager.instance();
        DiagramManager diagramManager = app.getDiagramManager();
        ProjectManager projectManager = app.getProjectManager();
        IProject project = projectManager.getProject();

        Map<String, Object> root = new LinkedHashMap<String, Object>();
        root.put("format", "VisualParadigmPluginExport");
        root.put("version", "1.0");
        root.put("source", "visual_paradigm_open_api");
        Map<String, Object> projectMap = new LinkedHashMap<String, Object>();
        projectMap.put("name", safe(project == null ? null : project.getName()));
        projectMap.put("path", safe(project == null || project.getProjectFile() == null ? null : project.getProjectFile().getAbsolutePath()));
        root.put("project", projectMap);

        List<Object> diagrams = new ArrayList<Object>();
        IDiagramUIModel[] selected = selectDiagrams(project, diagramManager, scope, diagramName);
        for (int i = 0; i < selected.length; i++) {
            IDiagramUIModel diagram = selected[i];
            if (diagram != null && isClassDiagram(diagram)) {
                diagrams.add(exportDiagram(diagram));
            }
        }
        root.put("diagrams", diagrams);
        return root;
    }

    private IDiagramUIModel[] selectDiagrams(IProject project, DiagramManager diagramManager, String scope, String diagramName) {
        if ("active".equalsIgnoreCase(safe(scope))) {
            IDiagramUIModel active = diagramManager.getActiveDiagram();
            return active == null ? new IDiagramUIModel[0] : new IDiagramUIModel[] { active };
        }
        IDiagramUIModel[] diagrams = project == null ? new IDiagramUIModel[0] : project.toDiagramArray();
        if (diagramName == null || diagramName.trim().isEmpty()) {
            return diagrams;
        }
        List<IDiagramUIModel> filtered = new ArrayList<IDiagramUIModel>();
        for (int i = 0; i < diagrams.length; i++) {
            if (diagrams[i] != null && diagramName.equals(diagrams[i].getName())) {
                filtered.add(diagrams[i]);
            }
        }
        return filtered.toArray(new IDiagramUIModel[filtered.size()]);
    }

    private Map<String, Object> exportDiagram(IDiagramUIModel diagram) {
        Map<String, Object> result = new LinkedHashMap<String, Object>();
        result.put("id", diagram.getId());
        result.put("name", diagram.getName());
        result.put("type", diagram.getType());
        result.put("documentation", safe(diagram.getDocumentation()));
        result.put("background", color(diagram.getDiagramBackground()));
        result.put("show_stereotypes", Boolean.valueOf(diagram.isShowStereotypes()));
        result.put("bounds", bounds(diagram.getX(), diagram.getY(), diagram.getWidth(), diagram.getHeight()));

        List<Object> classes = new ArrayList<Object>();
        List<Object> semanticClasses = new ArrayList<Object>();
        List<Object> associationClassArtifacts = new ArrayList<Object>();
        List<Object> relationships = new ArrayList<Object>();
        List<Object> notes = new ArrayList<Object>();
        List<Object> elements = new ArrayList<Object>();
        IDiagramElement[] diagramElements = diagram.toDiagramElementArray();
        for (int i = 0; i < diagramElements.length; i++) {
            IDiagramElement element = diagramElements[i];
            IModelElement model = element.getMetaModelElement();
            Map<String, Object> elementMap = exportElement(element, model);
            elements.add(elementMap);
            String modelType = safe(model == null ? null : model.getModelType());
            if ("Class".equals(modelType) || "AssociationClass".equals(modelType)) {
                Map<String, Object> classMap = exportClass(element, model);
                classes.add(classMap);
                if (isAssociationClassArtifact(element, model)) {
                    associationClassArtifacts.add(classMap);
                } else {
                    semanticClasses.add(classMap);
                }
            } else if (isRelationship(modelType)) {
                relationships.add(exportRelationship(element, model));
            } else if ("NOTE".equals(modelType)) {
                notes.add(exportNote(element, model));
            }
        }
        result.put("classes", classes);
        result.put("semantic_classes", semanticClasses);
        result.put("association_class_artifacts", associationClassArtifacts);
        result.put("relationships", relationships);
        result.put("notes", notes);
        result.put("elements", elements);
        result.put("normalized_summary", summarizeDiagram(result));
        return result;
    }

    private Map<String, Object> exportElement(IDiagramElement element, IModelElement model) {
        Map<String, Object> item = new LinkedHashMap<String, Object>();
        item.put("id", safe(invoke(element, "getId")));
        item.put("shape_type", safe(element.getShapeType()));
        item.put("model_id", safe(model == null ? null : model.getId()));
        item.put("model_type", safe(model == null ? null : model.getModelType()));
        item.put("model_name", safe(model == null ? null : model.getName()));
        item.put("bounds", bounds(element.getX(), element.getY(), element.getWidth(), element.getHeight()));
        item.put("background", color(element.getBackground()));
        item.put("foreground", color(element.getForeground()));
        return item;
    }

    private Map<String, Object> exportNote(IDiagramElement element, IModelElement model) {
        Map<String, Object> item = exportElement(element, model);
        item.put("name", safe(model == null ? null : model.getName()));
        item.put("documentation", safe(model == null ? null : model.getDocumentation()));
        item.put("text", firstNonEmpty(
                safe(model == null ? null : model.getName()),
                safe(model == null ? null : model.getDocumentation()),
                safe(invoke(model, "getPlainText"))));
        return item;
    }

    private Map<String, Object> exportClass(IDiagramElement element, IModelElement model) {
        Map<String, Object> item = exportElement(element, model);
        item.put("name", safe(model.getName()));
        item.put("documentation", safe(model.getDocumentation()));
        item.put("stereotypes", stereotypes(model));
        if (element instanceof IClassUIModel) {
            IClassUIModel shape = (IClassUIModel) element;
            Map<String, Object> shapeMap = new LinkedHashMap<String, Object>();
            shapeMap.put("fill_color", fillColor(shape));
            shapeMap.put("show_operation_type", Integer.valueOf(shape.getShowOperationType()));
            shapeMap.put("show_attribute_type", Integer.valueOf(shape.getShowAttributeType()));
            shapeMap.put("show_operation_signature", Boolean.valueOf(shape.isShowOperationSignature()));
            shapeMap.put("show_parameter_name_in_operation_signature", Boolean.valueOf(shape.isShowParameterNameInOperationSignature()));
            shapeMap.put("show_class_member_multiplicity", Boolean.valueOf(shape.isShowClassMemberMultiplicity()));
            shapeMap.put("show_attributes_property_modifiers", Integer.valueOf(shape.getShowAttributesPropertyModifiers()));
            shapeMap.put("show_empty_compartments", safe(invoke(shape, "getShowEmptyCompartments")));
            shapeMap.put("hidden_operations", modelNames(invoke(shape, "getHiddenOperations")));
            shapeMap.put("hidden_operation_models", modelNames(invoke(shape, "getHiddenOperationModels")));
            shapeMap.put("hidden_attributes", modelNames(invoke(shape, "getHiddenAttributes")));
            shapeMap.put("hidden_attribute_models", modelNames(invoke(shape, "getHiddenAttributeModels")));
            item.put("shape", shapeMap);
        }
        item.put("attributes", exportChildren(model, "toAttributeArray", element));
        item.put("operations", exportChildren(model, "toOperationArray", element));
        return item;
    }

    private List<Object> exportChildren(IModelElement model, String methodName, IDiagramElement ownerShape) {
        List<Object> children = new ArrayList<Object>();
        Object[] values = asArray(invoke(model, methodName));
        for (int i = 0; i < values.length; i++) {
            Object child = values[i];
            Map<String, Object> item = new LinkedHashMap<String, Object>();
            item.put("id", safe(invoke(child, "getId")));
            item.put("name", safe(invoke(child, "getName")));
            item.put("visibility", safe(invoke(child, "getVisibility")));
            item.put("type", firstNonEmpty(
                    safe(invoke(child, "getTypeAsString")),
                    safe(invoke(child, "getReturnTypeAsString")),
                    safe(invoke(child, "getType"))));
            item.put("multiplicity", safe(invoke(child, "getMultiplicity")));
            item.put("stereotypes", stereotypes(child));
            if (ownerShape instanceof IClassUIModel && child instanceof IModelElement) {
                ICompartmentColorModel colors = ((IClassUIModel) ownerShape).getCompartmentColorModel((IModelElement) child, false);
                if (colors != null) {
                    item.put("background", color(colors.getBackground()));
                    item.put("foreground", color(colors.getForeground()));
                }
            }
            children.add(item);
        }
        return children;
    }

    private Map<String, Object> exportRelationship(IDiagramElement element, IModelElement model) {
        Map<String, Object> item = exportElement(element, model);
        item.put("name", safe(model.getName()));
        item.put("documentation", safe(model.getDocumentation()));
        item.put("stereotypes", stereotypes(model));
        String type = safe(model.getModelType());
        item.put("type", type);
        if ("Association".equals(type)) {
            Object fromEnd = invoke(model, "getFromEnd");
            Object toEnd = invoke(model, "getToEnd");
            item.put("from_end", exportAssociationEnd(fromEnd));
            item.put("to_end", exportAssociationEnd(toEnd));
        } else {
            item.put("from", modelRef(invoke(model, "getFrom")));
            item.put("to", modelRef(invoke(model, "getTo")));
        }
        if (element instanceof IAssociationUIModel) {
            IAssociationUIModel shape = (IAssociationUIModel) element;
            Map<String, Object> shapeMap = new LinkedHashMap<String, Object>();
            shapeMap.put("show_stereotypes", Boolean.valueOf(shape.isShowStereotypes()));
            shapeMap.put("show_from_multiplicity", Boolean.valueOf(shape.isShowFromMultiplicity()));
            shapeMap.put("show_to_multiplicity", Boolean.valueOf(shape.isShowToMultiplicity()));
            shapeMap.put("show_navigation_arrows", Integer.valueOf(shape.getShowNavigationArrows()));
            item.put("shape", shapeMap);
        }
        return item;
    }

    private Map<String, Object> exportAssociationEnd(Object end) {
        Map<String, Object> item = new LinkedHashMap<String, Object>();
        item.put("id", safe(invoke(end, "getId")));
        item.put("name", safe(invoke(end, "getName")));
        item.put("type", modelRef(invoke(end, "getTypeAsModel")));
        if (((Map<?, ?>) item.get("type")).isEmpty()) {
            item.put("type", modelRef(invoke(end, "getType")));
        }
        item.put("multiplicity", safe(invoke(end, "getMultiplicity")));
        item.put("navigability", safe(invoke(end, "getNavigable")));
        item.put("aggregation_kind", safe(invoke(end, "getAggregationKind")));
        item.put("visibility", safe(invoke(end, "getVisibility")));
        return item;
    }

    private boolean isClassDiagram(IDiagramUIModel diagram) {
        return "ClassDiagram".equals(diagram.getType());
    }

    private boolean isRelationship(String modelType) {
        return "Association".equals(modelType)
                || "Dependency".equals(modelType)
                || "Generalization".equals(modelType)
                || "Realization".equals(modelType)
                || "AssociationClass".equals(modelType);
    }

    private boolean isAssociationClassArtifact(IDiagramElement element, IModelElement model) {
        String modelType = safe(model == null ? null : model.getModelType());
        String shapeType = safe(element == null ? null : element.getShapeType());
        String name = safe(model == null ? null : model.getName());
        return "AssociationClass".equals(modelType) || "AssociationClass".equals(shapeType) || name.isEmpty();
    }

    private Map<String, Object> summarizeDiagram(Map<String, Object> diagram) {
        Map<String, Object> summary = new LinkedHashMap<String, Object>();
        List<?> semantic = (List<?>) diagram.get("semantic_classes");
        List<?> artifacts = (List<?>) diagram.get("association_class_artifacts");
        List<?> relationships = (List<?>) diagram.get("relationships");
        List<?> notes = (List<?>) diagram.get("notes");
        summary.put("semantic_class_count", Integer.valueOf(semantic == null ? 0 : semantic.size()));
        summary.put("association_class_artifact_count", Integer.valueOf(artifacts == null ? 0 : artifacts.size()));
        summary.put("relationship_count", Integer.valueOf(relationships == null ? 0 : relationships.size()));
        summary.put("note_count", Integer.valueOf(notes == null ? 0 : notes.size()));
        summary.put("class_stereotypes", collectStereotypes(semantic));
        summary.put("relationship_stereotypes", collectStereotypes(relationships));
        return summary;
    }

    private List<Object> collectStereotypes(List<?> items) {
        List<Object> result = new ArrayList<Object>();
        if (items == null) {
            return result;
        }
        for (int i = 0; i < items.size(); i++) {
            Object raw = items.get(i);
            if (!(raw instanceof Map)) {
                continue;
            }
            Object stereotypes = ((Map<?, ?>) raw).get("stereotypes");
            Object[] values = asArray(stereotypes);
            for (int s = 0; s < values.length; s++) {
                String name = safe(values[s]);
                if (!name.isEmpty() && !result.contains(name)) {
                    result.add(name);
                }
            }
        }
        return result;
    }

    private List<Object> stereotypes(Object model) {
        List<Object> result = new ArrayList<Object>();
        Object[] stereotypes = asArray(invoke(model, "toStereotypeModelArray"));
        if (stereotypes.length == 0) {
            stereotypes = asArray(invoke(model, "toStereotypesModelArray"));
        }
        for (int i = 0; i < stereotypes.length; i++) {
            String name = safe(invoke(stereotypes[i], "getName"));
            if (!name.isEmpty()) {
                result.add(name);
            }
        }
        return result;
    }

    private Map<String, Object> modelRef(Object model) {
        Map<String, Object> result = new LinkedHashMap<String, Object>();
        if (model instanceof IModelElement) {
            IModelElement element = (IModelElement) model;
            result.put("id", safe(element.getId()));
            result.put("name", safe(element.getName()));
            result.put("type", safe(element.getModelType()));
        }
        return result;
    }

    private List<Object> modelNames(Object values) {
        List<Object> result = new ArrayList<Object>();
        Object[] array = asArray(values);
        for (int i = 0; i < array.length; i++) {
            Object value = array[i];
            Map<String, Object> item = new LinkedHashMap<String, Object>();
            item.put("id", safe(invoke(value, "getId")));
            item.put("name", safe(invoke(value, "getName")));
            item.put("type", safe(invoke(value, "getModelType")));
            result.add(item);
        }
        return result;
    }

    private Map<String, Object> bounds(int x, int y, int width, int height) {
        Map<String, Object> result = new LinkedHashMap<String, Object>();
        result.put("x", Integer.valueOf(x));
        result.put("y", Integer.valueOf(y));
        result.put("width", Integer.valueOf(width));
        result.put("height", Integer.valueOf(height));
        return result;
    }

    private List<Object> fillColor(IClassUIModel shape) {
        try {
            IShapeUIModelFillColor fill = shape.getFillColor();
            Object color = invoke(fill, "getColor1");
            if (color instanceof Color) {
                return color((Color) color);
            }
        } catch (Throwable ignore) {
            // Some VP editions omit the fill color wrapper for default styles.
        }
        return new ArrayList<Object>();
    }

    private List<Object> color(Color color) {
        List<Object> result = new ArrayList<Object>();
        if (color == null) {
            return result;
        }
        result.add(Integer.valueOf(color.getRed()));
        result.add(Integer.valueOf(color.getGreen()));
        result.add(Integer.valueOf(color.getBlue()));
        result.add(Integer.valueOf(color.getAlpha()));
        return result;
    }

    private Object[] asArray(Object value) {
        if (value instanceof Object[]) {
            return (Object[]) value;
        }
        if (value instanceof List) {
            return ((List<?>) value).toArray(new Object[((List<?>) value).size()]);
        }
        return new Object[0];
    }

    private Object invoke(Object target, String methodName) {
        if (target == null) {
            return null;
        }
        try {
            Method method = target.getClass().getMethod(methodName, new Class[0]);
            return method.invoke(target, new Object[0]);
        } catch (Throwable ignore) {
            return null;
        }
    }

    private String safe(Object value) {
        return value == null ? "" : String.valueOf(value);
    }

    private String firstNonEmpty(String a, String b, String c) {
        if (a != null && !a.isEmpty()) {
            return a;
        }
        if (b != null && !b.isEmpty()) {
            return b;
        }
        return c == null ? "" : c;
    }
}
