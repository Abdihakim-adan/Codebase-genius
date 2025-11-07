# doc_genie.jac - Documentation Generation Agent
# ==============================================

node documentation_root {
    has repo_url;
    has docs_path;
    has content;
    has generated_at;
}

walker doc_genie {
    has repo_url: str;
    has file_tree;
    has readme_summary;
    has code_graph;
    has output_path = "./outputs";
    has documentation = "";

    root {
        report "📝 Starting documentation generation...";
        
        # Generate documentation using Python helper
        here.documentation = py.doc_genie.generate_documentation(
            repo_url=here.repo_url,
            file_tree=here.file_tree,
            readme_summary=here.readme_summary,
            code_graph=here.code_graph
        );
        
        # Save documentation to file
        repo_name = here.extract_repo_name(here.repo_url);
        filename = here.output_path + "/" + repo_name + "/docs.md";
        std.file.save_str(filename, here.documentation);
        
        spawn here --> node::documentation_root(
            repo_url=here.repo_url,
            docs_path=filename,
            content=here.documentation,
            generated_at=std.now()
        );
        
        report "✅ Documentation generated: " + filename;
        
        yield report {
            "status": "success",
            "repo_url": here.repo_url,
            "documentation_path": filename,
            "documentation": here.documentation
        };
    }

    can extract_repo_name with doc_genie entry {
        parts = std.split(here.repo_url, "/");
        repo_name = parts[-1];
        if (repo_name.endswith(".git")) {
            repo_name = repo_name[:-4];
        }
        return repo_name;
    }
}