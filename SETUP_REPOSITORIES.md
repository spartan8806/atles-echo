# Repository Setup Guide

This guide will help you push the `atles-echo` project to both GitHub and Hugging Face.

## ✅ Git Repository Status

- [x] Git initialized
- [x] Initial commit created (3512f25)
- [x] .gitignore configured
- [x] README.md created

## 📦 Step 1: Create GitHub Repository

### Option A: Using GitHub CLI (Recommended)

```bash
# Install GitHub CLI if you haven't: https://cli.github.com/

# Authenticate
gh auth login

# Create the repository
gh repo create atles-echo --public --source=. --remote=origin --push
```

### Option B: Using GitHub Web Interface

1. Go to https://github.com/new
2. Set repository name: `atles-echo`
3. Description: "Your Semantic Digital Twin - AI-powered personal knowledge management system"
4. Choose **Public** (or Private if preferred)
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

7. Then push your local repository:

```bash
cd D:\.atles\atles-echo
git remote add origin https://github.com/spartan8806/atles-echo.git
git branch -M main
git push -u origin main
```

## 🤗 Step 2: Create Hugging Face Repository

### Option A: Using Hugging Face CLI

```bash
# Install huggingface_hub if you haven't
pip install huggingface_hub

# Login
huggingface-cli login

# Create and push to Hugging Face
cd D:\.atles\atles-echo
git remote add hf https://huggingface.co/spaces/spartan8806/atles-echo
git push hf main
```

### Option B: Using Hugging Face Web Interface

1. Go to https://huggingface.co/new-space
2. Set Space name: `atles-echo`
3. Choose SDK: **Gradio** (or **Streamlit** if you prefer)
4. License: **MIT**
5. Choose **Public**
6. Click "Create Space"

7. Then push your repository:

```bash
cd D:\.atles\atles-echo
git remote add hf https://huggingface.co/spaces/spartan8806/atles-echo
git push hf main
```

### Option C: Create as a Dataset Repository (Alternative)

If you want to host it as a dataset repository instead:

1. Go to https://huggingface.co/new-dataset
2. Set dataset name: `atles-echo`
3. License: **MIT**
4. Click "Create dataset"

```bash
cd D:\.atles\atles-echo
git remote add hf https://huggingface.co/datasets/spartan8806/atles-echo
git push hf main
```

## 🔄 Pushing to Both Repositories

After setting up both remotes, you can push to both at once:

```bash
# Push to GitHub
git push origin main

# Push to Hugging Face
git push hf main
```

Or create an alias to push to both:

```bash
# Add this to your git config
git config alias.pushall '!git push origin main && git push hf main'

# Then use:
git pushall
```

## 📋 Current Git Status

Run this to check everything:

```bash
cd D:\.atles\atles-echo
git status
git remote -v
git log --oneline -5
```

## 🔐 Authentication

### GitHub
- **HTTPS**: You'll be prompted for credentials (use Personal Access Token)
- **SSH**: Add your SSH key to GitHub: https://github.com/settings/keys

### Hugging Face
- Get your access token: https://huggingface.co/settings/tokens
- Use `huggingface-cli login` or set `HF_TOKEN` environment variable

## ✨ Next Steps

After pushing to both platforms:

1. **GitHub**: 
   - Add topics/tags: `ai`, `knowledge-management`, `semantic-search`, `embeddings`
   - Enable GitHub Pages (optional)
   - Set up GitHub Actions for CI/CD (optional)

2. **Hugging Face**:
   - Add a model card with detailed information
   - Tag appropriately: `nlp`, `embeddings`, `knowledge-base`
   - Link to your embedding model: `spartan8806/atles-champion-embedding`

## 🐛 Troubleshooting

### Large File Issues
If you encounter large file errors:

```bash
# Install Git LFS
git lfs install

# Track large files
git lfs track "*.safetensors"
git lfs track "*.bin"
git lfs track "*.faiss"

# Commit .gitattributes
git add .gitattributes
git commit -m "Configure Git LFS"
```

### Push Rejected
If push is rejected due to remote changes:

```bash
# Fetch and merge
git pull origin main --allow-unrelated-histories

# Or force push (use with caution)
git push origin main --force
```

## 📞 Need Help?

- GitHub Docs: https://docs.github.com/
- Hugging Face Docs: https://huggingface.co/docs
- Git Documentation: https://git-scm.com/doc

