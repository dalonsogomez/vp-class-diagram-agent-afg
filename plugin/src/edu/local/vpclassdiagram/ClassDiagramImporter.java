package edu.local.vpclassdiagram;

import com.vp.plugin.ApplicationManager;
import com.vp.plugin.DiagramManager;
import com.vp.plugin.ProjectManager;
import com.vp.plugin.diagram.IDiagramElement;
import com.vp.plugin.diagram.IDiagramUIModel;
import com.vp.plugin.diagram.ICompartmentColorModel;
import com.vp.plugin.diagram.connector.IAssociationClassUIModel;
import com.vp.plugin.diagram.connector.IAssociationUIModel;
import com.vp.plugin.diagram.format.IShapeUIModelFillColor;
import com.vp.plugin.diagram.shape.IClassUIModel;
import com.vp.plugin.diagram.shape.INoteUIModel;
import com.vp.plugin.model.IAssociation;
import com.vp.plugin.model.IAssociationClass;
import com.vp.plugin.model.IAssociationEnd;
import com.vp.plugin.model.IAttribute;
import com.vp.plugin.model.IClass;
import com.vp.plugin.model.IDependency;
import com.vp.plugin.model.IGeneralization;
import com.vp.plugin.model.IModelElement;
import com.vp.plugin.model.INOTE;
import com.vp.plugin.model.IOperation;
import com.vp.plugin.model.IParameter;
import com.vp.plugin.model.IProject;
import com.vp.plugin.model.IRealization;
import com.vp.plugin.model.factory.IModelElementFactory;

import java.awt.Color;
import java.awt.Point;
import java.io.File;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public class ClassDiagramImporter {
    private static final Color CANON_CLASS_FILL = new Color(122, 207, 245);
    private static final Color PRIMARY_KEY_BACKGROUND = new Color(255, 255, 255);
    private static final Color FOREIGN_KEY_FOREGROUND = new Color(255, 0, 0);

    /**
     * Colores canon afermosoga por estereotipo. Replica los pastel del Tema 3
     * UPSA (BDBOL, HealthTrack). Las claves se comparan en lowercase + trim.
     */
    private static final Map<String, Color> CANON_COLORS_BY_STEREOTYPE = new HashMap<String, Color>();
    static {
        // Vista Lógica WAE (modo C lowercase + variantes mayúsculas)
        CANON_COLORS_BY_STEREOTYPE.put("página cte",       new Color(227, 242, 253)); // azul claro
        CANON_COLORS_BY_STEREOTYPE.put("página cliente",   new Color(227, 242, 253));
        CANON_COLORS_BY_STEREOTYPE.put("página pte",       new Color(227, 242, 253));
        CANON_COLORS_BY_STEREOTYPE.put("página servidor",  new Color(255, 235, 238)); // rojo claro
        CANON_COLORS_BY_STEREOTYPE.put("formulario html",  new Color(243, 229, 245)); // morado claro
        CANON_COLORS_BY_STEREOTYPE.put("formulario HTML",  new Color(243, 229, 245));
        CANON_COLORS_BY_STEREOTYPE.put("link parameter",   new Color(255, 248, 225)); // amarillo claro
        CANON_COLORS_BY_STEREOTYPE.put("hoja estilo",      new Color(236, 239, 241)); // gris claro
        // Vista de Componentes
        CANON_COLORS_BY_STEREOTYPE.put("página estática",  new Color(232, 245, 233)); // verde menta
        CANON_COLORS_BY_STEREOTYPE.put("página dinámica",  new Color(252, 228, 236)); // rosa claro
        // Mapa de Navegación
        CANON_COLORS_BY_STEREOTYPE.put("pantalla",         new Color(255, 243, 224)); // beige
        CANON_COLORS_BY_STEREOTYPE.put("formulario",       new Color(255, 224, 178)); // naranja claro
        // Análisis OO
        CANON_COLORS_BY_STEREOTYPE.put("boundary",         new Color(255, 243, 224));
        CANON_COLORS_BY_STEREOTYPE.put("control",          new Color(232, 245, 233));
        CANON_COLORS_BY_STEREOTYPE.put("entity",           new Color(255, 253, 231));
    }

    public void importSpec(File specFile, boolean saveProject, boolean commandLine) throws Exception {
        Object parsed = MiniJson.parse(specFile);
        Map<String, Object> root = MiniJson.asObject(parsed, "root");
        Map<String, Object> diagramSpec = MiniJson.optionalObject(root.get("diagram"));
        String diagramName = MiniJson.string(diagramSpec.get("name"), "Generated Class Diagram");
        String layout = MiniJson.string(diagramSpec.get("layout"), "hierarchical");

        ApplicationManager app = ApplicationManager.instance();
        DiagramManager diagramManager = app.getDiagramManager();
        ProjectManager projectManager = app.getProjectManager();
        IModelElementFactory factory = IModelElementFactory.instance();

        // PATCH #4 (2026-04-29): evitar diagramas duplicados al re-importar.
        // Antes el plugin SIEMPRE creaba un IClassDiagramUIModel nuevo; al
        // re-importar el mismo spec, el diagrama del template quedaba intacto
        // y aparecia un segundo diagrama con identico nombre. Aqui buscamos
        // un diagrama existente que coincida exactamente por nombre y, si
        // existe, lo borramos antes de crear el nuevo. Solo borramos cuando
        // hay coincidencia completa: cualquier otro diagrama del proyecto
        // (BD vs Vista Logica vs Mapa Navegacion) queda intacto.
        IProject project = projectManager.getProject();
        if (project != null) {
            IDiagramUIModel[] existing = project.toDiagramArray();
            if (existing != null) {
                for (int i = 0; i < existing.length; i++) {
                    IDiagramUIModel d = existing[i];
                    if (d != null && diagramName.equals(d.getName())) {
                        d.closeDiagram();
                        d.delete();
                    }
                }
            }
        }

        IDiagramUIModel diagram = diagramManager.createDiagram(DiagramManager.DIAGRAM_TYPE_CLASS_DIAGRAM);
        diagram.setName(diagramName);
        diagram.setShowStereotypes(true);

        Map<String, IModelElement> models = new HashMap<String, IModelElement>();
        Map<String, IDiagramElement> shapes = new HashMap<String, IDiagramElement>();

        List<Object> classSpecs = MiniJson.optionalList(root.get("classes"));
        for (int i = 0; i < classSpecs.size(); i++) {
            Map<String, Object> classSpec = MiniJson.asObject(classSpecs.get(i), "classes[" + i + "]");
            String id = requiredString(classSpec, "id");
            IClass model = createClass(factory, classSpec);
            models.put(id, model);
            IDiagramElement shape = diagramManager.createDiagramElement(diagram, model);
            applyShapeOptions((IClassUIModel) shape, model, classSpec, i);
            shapes.put(id, shape);
        }

        List<Object> relationships = MiniJson.optionalList(root.get("relationships"));
        for (int i = 0; i < relationships.size(); i++) {
            Map<String, Object> rel = MiniJson.asObject(relationships.get(i), "relationships[" + i + "]");
            createRelationship(factory, diagramManager, diagram, rel, models, shapes);
        }

        createDiagramDocumentationNote(
                factory,
                diagramManager,
                diagram,
                MiniJson.string(diagramSpec.get("documentation"), ""),
                MiniJson.optionalObject(diagramSpec.get("documentation_position")));

        if (!"manual".equalsIgnoreCase(layout)) {
            int layoutType = DiagramManager.LAYOUT_HIERARCHIC;
            if ("orthogonal".equalsIgnoreCase(layout)) {
                layoutType = DiagramManager.LAYOUT_ORTHOGONAL;
            } else if ("organic".equalsIgnoreCase(layout)) {
                layoutType = DiagramManager.LAYOUT_ORGANIC;
            }
            diagramManager.layout(diagram, layoutType);
        }

        if (!commandLine) {
            diagramManager.openDiagram(diagram);
        }
        if (saveProject) {
            projectManager.saveProject();
        }
    }

    private IClass createClass(IModelElementFactory factory, Map<String, Object> classSpec) {
        IClass model = factory.createClass();
        String name = requiredString(classSpec, "name");
        String type = MiniJson.string(classSpec.get("type"), "class");
        model.setName(name);
        if ("abstract".equalsIgnoreCase(type)) {
            model.setAbstract(true);
        } else if ("interface".equalsIgnoreCase(type)) {
            model.addStereotype("Interface");
        } else if ("enum".equalsIgnoreCase(type)) {
            model.addStereotype("Enumeration");
        }
        applyStereotypes(model, MiniJson.optionalList(classSpec.get("stereotypes")));

        String notes = MiniJson.string(classSpec.get("notes"), "");
        String documentation = MiniJson.string(classSpec.get("documentation"), "");
        String combinedDocumentation = documentation;
        if (combinedDocumentation.isEmpty()) {
            combinedDocumentation = notes;
        } else if (!notes.isEmpty()) {
            combinedDocumentation = documentation + "\n\n" + notes;
        }
        if (!combinedDocumentation.isEmpty()) {
            model.setDocumentation(combinedDocumentation);
        }

        List<Object> attributes = MiniJson.optionalList(classSpec.get("attributes"));
        for (int i = 0; i < attributes.size(); i++) {
            Map<String, Object> attrSpec = MiniJson.asObject(attributes.get(i), "attribute");
            IAttribute attribute = factory.createAttribute();
            attribute.setName(requiredString(attrSpec, "name"));
            String attrType = MiniJson.string(attrSpec.get("type"), "");
            if (!attrType.isEmpty()) {
                attribute.setType(attrType);
            }
            attribute.setVisibility(attributeVisibility(MiniJson.string(attrSpec.get("visibility"), "-")));
            String multiplicity = MiniJson.string(attrSpec.get("multiplicity"), "");
            if (!multiplicity.isEmpty()) {
                attribute.setMultiplicity(multiplicity);
            }
            model.addAttribute(attribute);
        }

        List<Object> operations = MiniJson.optionalList(classSpec.get("operations"));
        for (int i = 0; i < operations.size(); i++) {
            Map<String, Object> opSpec = MiniJson.asObject(operations.get(i), "operation");
            IOperation operation = factory.createOperation();
            operation.setName(requiredString(opSpec, "name"));
            operation.setVisibility(operationVisibility(MiniJson.string(opSpec.get("visibility"), "+")));
            String returnType = MiniJson.string(opSpec.get("return_type"), "");
            if (!returnType.isEmpty()) {
                operation.setReturnType(returnType);
            }
            List<Object> params = MiniJson.optionalList(opSpec.get("parameters"));
            for (int p = 0; p < params.size(); p++) {
                Map<String, Object> paramSpec = MiniJson.asObject(params.get(p), "parameter");
                IParameter parameter = factory.createParameter();
                parameter.setName(requiredString(paramSpec, "name"));
                String paramType = MiniJson.string(paramSpec.get("type"), "");
                if (!paramType.isEmpty()) {
                    parameter.setType(paramType);
                }
                operation.addParameter(parameter);
            }
            model.addOperation(operation);
        }
        return model;
    }

    private void applyShapeOptions(IClassUIModel shape, IClass model, Map<String, Object> classSpec, int index) {
        Map<String, Object> position = MiniJson.optionalObject(classSpec.get("position"));
        int x = MiniJson.integer(position.get("x"), 80 + (index % 3) * 260);
        int y = MiniJson.integer(position.get("y"), 80 + (index / 3) * 180);
        int width = MiniJson.integer(position.get("width"), 220);
        int height = MiniJson.integer(position.get("height"), 120);
        shape.setBounds(x, y, width, height);
        boolean showOperations = Boolean.TRUE.equals(classSpec.get("show_operations"));
        // PATCH #7 (2026-04-29): el canónico AFG usa
        //   ShowOperationSignature="true"  (firma visible: nombre + paréntesis)
        //   ShowOperationType="0"          (= OP_SHOW_TYPE_NONE: SIN tipos de retorno)
        // Antes acoplabamos las dos flags via showOperations, asi que cuando
        // mostrabamos ops salian con tipos (ShowOperationType=ALL) y eso no es
        // el estilo de la profesora. Ahora "ops visibles" = firma SIN tipos,
        // y "ops ocultas" = ambas en NONE/false.
        if (showOperations) {
            shape.setShowOperationSignature(true);
            shape.setShowOperationType(IClassUIModel.OP_SHOW_TYPE_NONE);
        } else {
            shape.setShowOperationSignature(false);
            shape.setShowOperationType(IClassUIModel.OP_SHOW_TYPE_NONE);
            hideOperations(shape, model);
        }
        invokeNoThrow(shape, "setShowEmptyCompartments", new Class[] { boolean.class }, new Object[] { Boolean.FALSE });
        shape.setShowParameterNameInOperationSignature(true);
        // PATCH #1 (2026-04-29): canónico AFG tiene LShCmMl="false" y
        // ShowAttributesPropertyModifiers="0" en 39/39 clases. Antes salía
        // "{unique}" en cada atributo porque mostrabamos modificadores de
        // miembros y la multiplicidad de los atributos (Multiplicity="Unspecified"
        // → {unique}). Apagamos ambos para coincidir con el canónico.
        shape.setShowClassMemberMultiplicity(false);
        shape.setShowAttributesPropertyModifiers(0);
        shape.setRequestResetCaption(true);
        // PATCH #3 (2026-04-29): pedimos a VP que ajuste la caja al contenido
        // tras la importación. El generador (Patch #2) ya entrega tamaños
        // pequeños (170×85) como "hint" inicial; con setRequestFitSize(true)
        // VP los redimensiona a la altura/anchura realmente necesarias.
        // Sin esto, las cajas se quedaban en el tamaño hard-coded y no
        // coincidían con la silueta variable del canónico (H entre 55 y 110).
        shape.setRequestFitSize(true);
        applyClassFillColor(shape, classSpec);
        applyAttributeCompartmentColors(shape, model, classSpec);
    }

    private void applyClassFillColor(IClassUIModel shape, Map<String, Object> classSpec) {
        Color color = colorFromList(classSpec.get("fill_color"), CANON_CLASS_FILL);
        try {
            IShapeUIModelFillColor fill = shape.getFillColor();
            if (fill != null) {
                fill.setType(1);
                fill.setTransparency(0);
                fill.setColor1(color);
            }
        } catch (Throwable ignore) {
            // Leave Visual Paradigm's default appearance if this API changes.
        }
    }

    private void hideOperations(IClassUIModel shape, IClass model) {
        try {
            Object operations = invokeNoThrow(model, "toOperationArray", new Class[0], new Object[0]);
            if (operations != null) {
                invokeNoThrow(shape, "setHiddenOperations", new Class[] { operations.getClass() }, new Object[] { operations });
            }
        } catch (Throwable ignore) {
            // Visual Paradigm editions have changed this method name/signature;
            // leaving signatures disabled still keeps operations out of sight.
        }
        try {
            Object operations = invokeNoThrow(model, "toOperationArray", new Class[0], new Object[0]);
            if (operations instanceof Object[]) {
                Object[] values = (Object[]) operations;
                IModelElement[] elements = new IModelElement[values.length];
                for (int i = 0; i < values.length; i++) {
                    elements[i] = (IModelElement) values[i];
                }
                invokeNoThrow(shape, "setHiddenOperationModels", new Class[] { IModelElement[].class }, new Object[] { elements });
            }
        } catch (Throwable ignore) {
            // Fallback only; setHiddenOperations is enough on current VP 17.x.
        }
    }

    private Object invokeNoThrow(Object target, String methodName, Class[] parameterTypes, Object[] args) {
        if (target == null) {
            return null;
        }
        try {
            Method method = target.getClass().getMethod(methodName, parameterTypes);
            return method.invoke(target, args);
        } catch (Throwable ignore) {
            return null;
        }
    }

    private void applyAttributeCompartmentColors(IClassUIModel shape, IClass model, Map<String, Object> classSpec) {
        List<Object> attributes = MiniJson.optionalList(classSpec.get("attributes"));
        for (int i = 0; i < attributes.size(); i++) {
            Map<String, Object> attrSpec = MiniJson.asObject(attributes.get(i), "attribute");
            String attrName = MiniJson.string(attrSpec.get("name"), "");
            if (attrName.isEmpty()) {
                continue;
            }
            IAttribute attribute = model.getAttributeByName(attrName);
            if (attribute == null) {
                continue;
            }
            ICompartmentColorModel colorModel = shape.getCompartmentColorModel(attribute, true);
            if (colorModel == null) {
                continue;
            }
            String keyRole = MiniJson.string(attrSpec.get("key_role"), "none");
            Color background = colorFromList(
                    attrSpec.get("background"),
                    ("primary".equals(keyRole) || "primary_foreign".equals(keyRole)) ? PRIMARY_KEY_BACKGROUND : null);
            Color foreground = colorFromList(
                    attrSpec.get("foreground"),
                    ("foreign".equals(keyRole) || "primary_foreign".equals(keyRole)) ? FOREIGN_KEY_FOREGROUND : null);
            if (background != null) {
                colorModel.setBackground(background);
            }
            if (foreground != null) {
                colorModel.setForeground(foreground);
            }
        }
    }

    private void createRelationship(
            IModelElementFactory factory,
            DiagramManager diagramManager,
            IDiagramUIModel diagram,
            Map<String, Object> rel,
            Map<String, IModelElement> models,
            Map<String, IDiagramElement> shapes) {
        String type = MiniJson.string(rel.get("type"), "association").toLowerCase();
        String fromId = requiredString(rel, "from");
        String toId = requiredString(rel, "to");
        IModelElement from = requireModel(models, fromId);
        IModelElement to = requireModel(models, toId);
        IDiagramElement fromShape = requireShape(shapes, fromId);
        IDiagramElement toShape = requireShape(shapes, toId);
        String name = MiniJson.string(rel.get("name"), "");

        IModelElement relationship;
        IAssociation associationForAssociationClass = null;
        if ("generalization".equals(type)) {
            IGeneralization generalization = factory.createGeneralization();
            generalization.setFrom(from);
            generalization.setTo(to);
            relationship = generalization;
        } else if ("realization".equals(type)) {
            IRealization realization = factory.createRealization();
            realization.setFrom(from);
            realization.setTo(to);
            relationship = realization;
        } else if ("dependency".equals(type)) {
            IDependency dependency = factory.createDependency();
            dependency.setFrom(from);
            dependency.setTo(to);
            relationship = dependency;
        } else {
            IAssociation association = factory.createAssociation();
            association.setFrom(from);
            association.setTo(to);
            applyAssociationEnds(association, rel, type);
            relationship = association;
            associationForAssociationClass = association;
        }
        if (!name.isEmpty()) {
            relationship.setName(name);
        }
        applyStereotypes(relationship, MiniJson.optionalList(rel.get("stereotypes")));
        Point[] connectorPoints = connectorPoints(rel.get("waypoints"));
        IDiagramElement connector = diagramManager.createConnector(
                diagram,
                relationship,
                fromShape,
                toShape,
                connectorPoints);
        if (connector instanceof IAssociationUIModel) {
            IAssociationUIModel associationShape = (IAssociationUIModel) connector;
            associationShape.setShowStereotypes(true);
            associationShape.setShowFromMultiplicity(true);
            associationShape.setShowToMultiplicity(true);
            Object showNavigation = rel.get("show_navigation_arrows");
            if (Boolean.TRUE.equals(showNavigation)) {
                associationShape.setShowNavigationArrows(IAssociationUIModel.SHOW_NAVIGATION_ARROWS_SHOW_ALL_ARROWS_AND_CROSSES);
            } else if (Boolean.FALSE.equals(showNavigation)) {
                associationShape.setShowNavigationArrows(IAssociationUIModel.SHOW_NAVIGATION_ARROWS_HIDE_ALL_ARROWS_AND_CROSSES);
            } else {
                // PATCH #9 (2026-04-29): si el spec no especifica navegabilidad
                // ni show_navigation_arrows, el canónico AFG (project.xml de
                // Gestion_BDBIblio) tiene from_navigability="" y
                // to_navigability="" en todas las asociaciones del BD, sin
                // puntas de flecha. VP por defecto SÍ muestra flechas si no
                // se invoca setShowNavigationArrows, asi que aqui las ocultamos
                // explicitamente cuando AMBOS extremos tienen navegabilidad
                // unspecified. Si cualquiera de los extremos esta marcado como
                // 'navigable' (caso WAE en Vista Logica), respetamos VP.
                String fromNav = MiniJson.string(rel.get("from_navigability"), "");
                String toNav = MiniJson.string(rel.get("to_navigability"), "");
                if (fromNav.isEmpty() && toNav.isEmpty()) {
                    associationShape.setShowNavigationArrows(IAssociationUIModel.SHOW_NAVIGATION_ARROWS_HIDE_ALL_ARROWS_AND_CROSSES);
                }
            }
        }
        // PATCH #11.3 + PATCH #11.4 (2026-04-29): re-aplicar navigability a los
        // ends tras createConnector y forzar dirty flag.
        //
        // #11.3: createConnector reinicializa los AssociationEnd a defaults
        // tras applyAssociationEnds, así que aquí re-aplicamos setNavigable
        // sobre los ends finales del modelo persistido.
        //
        // #11.4: VP en headless (com.vp.cmd.Plugin) NO marca el modelo como
        // dirty cuando setNavigable recibe un valor que coincide con el
        // default interno. Resultado v6: el campo `navigable=` no aparece
        // en el SQLite aunque el spec emita from_navigability='navigable'.
        // Workaround: pasar primero por NAVIGABLE_NON_NAVIGABLE (un valor
        // no-default y distinto del objetivo) y después por el valor real.
        // Esto fuerza dos PropertyChange events que sí persisten al .vpp.
        if (relationship instanceof IAssociation) {
            IAssociation assoc = (IAssociation) relationship;
            reapplyAggregationKind(assoc, rel, type);
            String fromNav = MiniJson.string(rel.get("from_navigability"), "");
            String toNav = MiniJson.string(rel.get("to_navigability"), "");
            if (!fromNav.isEmpty()) {
                IAssociationEnd fromEnd = (IAssociationEnd) assoc.getFromEnd();
                fromEnd.setNavigable(IAssociationEnd.NAVIGABLE_NON_NAVIGABLE);
                fromEnd.setNavigable(navigability(fromNav));
            }
            if (!toNav.isEmpty()) {
                IAssociationEnd toEnd = (IAssociationEnd) assoc.getToEnd();
                toEnd.setNavigable(IAssociationEnd.NAVIGABLE_NON_NAVIGABLE);
                toEnd.setNavigable(navigability(toNav));
            }
        }
        connector.setRequestResetCaption(true);
        createAssociationClassConnector(
                factory,
                diagramManager,
                diagram,
                rel,
                associationForAssociationClass,
                connector,
                models,
                shapes);
    }

    private void reapplyAggregationKind(IAssociation association, Map<String, Object> rel, String type) {
        String explicitAggregationKind = MiniJson.string(rel.get("aggregation_kind"), "");
        String targetKind = "";
        if (!explicitAggregationKind.isEmpty()) {
            targetKind = aggregationKind(explicitAggregationKind);
        } else if ("aggregation".equals(type) || "composition".equals(type)) {
            targetKind = "composition".equals(type)
                    ? IAssociationEnd.AGGREGATION_KIND_COMPOSITED
                    : IAssociationEnd.AGGREGATION_KIND_AGGREGATION;
        }
        if (targetKind.isEmpty() || IAssociationEnd.AGGREGATION_KIND_NONE.equals(targetKind)) {
            return;
        }
        String end = MiniJson.string(rel.get("aggregation_end"), "from");
        IAssociationEnd associationEnd = "to".equalsIgnoreCase(end)
                ? (IAssociationEnd) association.getToEnd()
                : (IAssociationEnd) association.getFromEnd();
        associationEnd.setAggregationKind(IAssociationEnd.AGGREGATION_KIND_NONE);
        associationEnd.setAggregationKind(targetKind);
    }

    private Point[] connectorPoints(Object raw) {
        List<Object> values = MiniJson.optionalList(raw);
        if (values.isEmpty()) {
            return null;
        }
        Point[] points = new Point[values.size()];
        for (int i = 0; i < values.size(); i++) {
            Object value = values.get(i);
            if (value instanceof List) {
                List<Object> pair = MiniJson.optionalList(value);
                int x = pair.size() > 0 ? MiniJson.integer(pair.get(0), 0) : 0;
                int y = pair.size() > 1 ? MiniJson.integer(pair.get(1), 0) : 0;
                points[i] = new Point(x, y);
            } else {
                Map<String, Object> point = MiniJson.optionalObject(value);
                points[i] = new Point(
                        MiniJson.integer(point.get("x"), 0),
                        MiniJson.integer(point.get("y"), 0));
            }
        }
        return points;
    }

    private void createAssociationClassConnector(
            IModelElementFactory factory,
            DiagramManager diagramManager,
            IDiagramUIModel diagram,
            Map<String, Object> rel,
            IAssociation association,
            IDiagramElement associationConnector,
            Map<String, IModelElement> models,
            Map<String, IDiagramElement> shapes) {
        String associationClassId = MiniJson.string(rel.get("association_class"), "");
        if (associationClassId.isEmpty() || association == null) {
            return;
        }
        IDiagramElement associationClassShape = shapes.get(associationClassId);
        if (associationClassShape == null) {
            return;
        }
        IAssociationClass associationClass = factory.createAssociationClass();
        associationClass.setFrom(association);
        associationClass.setTo(requireModel(models, associationClassId));
        IDiagramElement connector = diagramManager.createConnector(
                diagram,
                associationClass,
                associationConnector,
                associationClassShape,
                (Point[]) null);
        if (connector instanceof IAssociationClassUIModel) {
            ((IAssociationClassUIModel) connector).setRequestResetCaption(true);
        }
        connector.setRequestResetCaption(true);
    }

    private void createDiagramDocumentationNote(
            IModelElementFactory factory,
            DiagramManager diagramManager,
            IDiagramUIModel diagram,
            String documentation,
            Map<String, Object> position) {
        if (documentation == null || documentation.trim().isEmpty()) {
            return;
        }
        INOTE note = factory.createNOTE();
        note.setName(documentation);
        note.setDocumentation(documentation);
        IDiagramElement noteShape = diagramManager.createDiagramElement(diagram, note);
        int x = MiniJson.integer(position.get("x"), 60);
        int y = MiniJson.integer(position.get("y"), 40);
        int width = MiniJson.integer(position.get("width"), 520);
        int height = MiniJson.integer(position.get("height"), 180);
        noteShape.setBounds(x, y, width, height);
        noteShape.setRequestResetCaption(false);
    }

    private void applyStereotypes(IModelElement model, List<Object> stereotypes) {
        for (int i = 0; i < stereotypes.size(); i++) {
            String stereotype = MiniJson.string(stereotypes.get(i), "");
            if (!stereotype.isEmpty()) {
                model.addStereotype(stereotype);
            }
        }
    }

    private void applyAssociationEnds(IAssociation association, Map<String, Object> rel, String type) {
        IAssociationEnd fromEnd = (IAssociationEnd) association.getFromEnd();
        IAssociationEnd toEnd = (IAssociationEnd) association.getToEnd();
        // PATCH #11.7 REVERTIDO (2026-04-29): el setType en los ends rompía
        // la importación del Vista Lógica (probable ClassCastException en
        // associations con <<link parameter>> association_class). Además,
        // verificación empírica: tener type=<...> en el end NO basta para
        // que VP en CLI persista `navigable=N` (BD del v9 tenía 8/8 con
        // type pero 0/8 con navigable=). Persistir navigable= desde el
        // modo headless `com.vp.cmd.Plugin` parece no ser posible con la
        // API documentada. Aceptado como limitación: las flechas en role B
        // del VL canónico no se replican; la direccionalidad WAE se lee
        // del stereotype textual <<link>>/<<submit>>/<<build>> junto a
        // cada línea, que VP renderiza correctamente.
        String fromMultiplicity = MiniJson.string(rel.get("from_multiplicity"), "");
        String toMultiplicity = MiniJson.string(rel.get("to_multiplicity"), "");
        String fromRole = MiniJson.string(rel.get("from_role"), "");
        String toRole = MiniJson.string(rel.get("to_role"), "");
        if (!fromMultiplicity.isEmpty()) {
            fromEnd.setMultiplicity(fromMultiplicity);
        }
        if (!toMultiplicity.isEmpty()) {
            toEnd.setMultiplicity(toMultiplicity);
        }
        if (!fromRole.isEmpty()) {
            fromEnd.setName(fromRole);
        }
        if (!toRole.isEmpty()) {
            toEnd.setName(toRole);
        }
        if ("aggregation".equals(type) || "composition".equals(type)) {
            String aggregationKind = "composition".equals(type)
                    ? IAssociationEnd.AGGREGATION_KIND_COMPOSITED
                    : IAssociationEnd.AGGREGATION_KIND_AGGREGATION;
            String end = MiniJson.string(rel.get("aggregation_end"), "from");
            if ("to".equalsIgnoreCase(end)) {
                toEnd.setAggregationKind(aggregationKind);
            } else {
                fromEnd.setAggregationKind(aggregationKind);
            }
        }
        String explicitAggregationKind = MiniJson.string(rel.get("aggregation_kind"), "");
        if (!explicitAggregationKind.isEmpty()) {
            String end = MiniJson.string(rel.get("aggregation_end"), "from");
            if ("to".equalsIgnoreCase(end)) {
                toEnd.setAggregationKind(aggregationKind(explicitAggregationKind));
            } else {
                fromEnd.setAggregationKind(aggregationKind(explicitAggregationKind));
            }
        }
        String fromNavigability = MiniJson.string(rel.get("from_navigability"), "");
        String toNavigability = MiniJson.string(rel.get("to_navigability"), "");
        if (!fromNavigability.isEmpty()) {
            fromEnd.setNavigable(navigability(fromNavigability));
        }
        if (!toNavigability.isEmpty()) {
            toEnd.setNavigable(navigability(toNavigability));
        }
    }

    private String aggregationKind(String value) {
        if ("composition".equalsIgnoreCase(value)
                || "composite".equalsIgnoreCase(value)
                || "composited".equalsIgnoreCase(value)) {
            return IAssociationEnd.AGGREGATION_KIND_COMPOSITED;
        }
        if ("aggregation".equalsIgnoreCase(value) || "shared".equalsIgnoreCase(value)) {
            return IAssociationEnd.AGGREGATION_KIND_AGGREGATION;
        }
        return IAssociationEnd.AGGREGATION_KIND_NONE;
    }

    private int navigability(String value) {
        if ("navigable".equalsIgnoreCase(value)) {
            return IAssociationEnd.NAVIGABLE_NAVIGABLE;
        }
        if ("non_navigable".equalsIgnoreCase(value) || "non-navigable".equalsIgnoreCase(value)) {
            return IAssociationEnd.NAVIGABLE_NON_NAVIGABLE;
        }
        return IAssociationEnd.NAVIGABLE_UNSPECIFIED;
    }

    private Color colorFromList(Object raw, Color defaultColor) {
        if (raw == null) {
            return defaultColor;
        }
        List<Object> values = MiniJson.optionalList(raw);
        if (values.size() < 3) {
            return defaultColor;
        }
        return new Color(
                clampColor(MiniJson.integer(values.get(0), 0)),
                clampColor(MiniJson.integer(values.get(1), 0)),
                clampColor(MiniJson.integer(values.get(2), 0)));
    }

    private int clampColor(int value) {
        return Math.max(0, Math.min(255, value));
    }

    private String requiredString(Map<String, Object> map, String key) {
        String value = MiniJson.string(map.get(key), "");
        if (value.isEmpty()) {
            throw new IllegalArgumentException("Missing required field: " + key);
        }
        return value;
    }

    private IModelElement requireModel(Map<String, IModelElement> models, String id) {
        IModelElement model = models.get(id);
        if (model == null) {
            throw new IllegalArgumentException("Unknown class id in relationship: " + id);
        }
        return model;
    }

    private IDiagramElement requireShape(Map<String, IDiagramElement> shapes, String id) {
        IDiagramElement shape = shapes.get(id);
        if (shape == null) {
            throw new IllegalArgumentException("No shape for class id: " + id);
        }
        return shape;
    }

    private String attributeVisibility(String value) {
        if ("+".equals(value) || "public".equalsIgnoreCase(value)) {
            return IAttribute.VISIBILITY_PUBLIC;
        }
        if ("#".equals(value) || "protected".equalsIgnoreCase(value)) {
            return IAttribute.VISIBILITY_PROTECTED;
        }
        if ("~".equals(value) || "package".equalsIgnoreCase(value)) {
            return IAttribute.VISIBILITY_PACKAGE;
        }
        return IAttribute.VISIBILITY_PRIVATE;
    }

    private String operationVisibility(String value) {
        if ("-".equals(value) || "private".equalsIgnoreCase(value)) {
            return IOperation.VISIBILITY_PRIVATE;
        }
        if ("#".equals(value) || "protected".equalsIgnoreCase(value)) {
            return IOperation.VISIBILITY_PROTECTED;
        }
        if ("~".equals(value) || "package".equalsIgnoreCase(value)) {
            return IOperation.VISIBILITY_PACKAGE;
        }
        return IOperation.VISIBILITY_PUBLIC;
    }
}
