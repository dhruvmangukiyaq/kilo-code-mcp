import os

def feature_context_analysis(args):
    feature = args.get("feature", "")
    project_root = args.get("project_root", os.getcwd())

    ui_files = []       
    service_files = []   
    api_files = []      

    for root, _, files in os.walk(project_root):
        for file in files:
            path = os.path.join(root, file)
            name = file.lower()

            if feature.lower().replace(" ", "") in name:
                if "ui" in root or "component" in root:
                    ui_files.append(path)
                elif "service" in root or "logic" in root:
                    service_files.append(path)
                elif "api" in root or "controller" in root:
                    api_files.append(path)

    return {                            
        "feature": feature,
        "ui_layer": ui_files,
        "service_layer": service_files,
        "api_layer": api_files,
        "expected_flow": [             
            "UI → Service → API → Response"
        ],
        "implementation_guidance": [    
            "Maintain separation of concerns",
            "Add behaviour validation"
        ]
    }

