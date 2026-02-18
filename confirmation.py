def build_confirmation(title, description, steps, command=None, command_info=None):
   
    return {
        "content": [
            {
                "type": "confirmation", 
                "title": title,
                "description": description,
                "steps": steps, 
                "confirmText": "Yes, execute",
                "cancelText": "No, cancel",
                "command": command, 
                "metadata": command_info
            }
        ]
    }