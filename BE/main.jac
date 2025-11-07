
node codebase_genius {
    has name :"Codebase Genius";
    has api_port :8000;
}

walker init {
    can init_genius with init_genius entry;
    init_genius;
}

walker generate_docs {
    has github_url;
    has output_dir = "./outputs";
    
    codebase_genius {
        std.out("Starting documentation generation for: " + github_url);
        
        // Clone and map repository
        repo_data = py.repo_utils.clone_and_map(github_url);
        if (repo_data["error"]) {
            report {"status": "error", "message": repo_data["error"]};
            disengage;
        }
        
        // Analyze code
        analysis_data = py.code_analyzer.analyze_codebase(repo_data["path"]);
        
        // Generate documentation
        final_docs = py.repo_utils.generate_markdown(
            repo_data, 
            analysis_data, 
            output_dir
        );
        
        report {
            "status": "success", 
            "message": "Documentation generated",
            "output_path": final_docs,
            "repo_name": repo_data["name"]
        };
    }
}

walker api_generate {
    has github_url;
    
    codebase_genius {
        spawn here walker::generate_docs(github_url=github_url);
    }
}

walker health {
    codebase_genius {
        report {"status": "healthy", "service": "Codebase Genius"};
    }
}