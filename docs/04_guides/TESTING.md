# 🧪 Testing ATLES-ECHO

Quick guide to test your semantic digital twin!

---

## ✅ **Bug Fixed!**

The `asyncio` import is now added. Backend should start successfully!

---

## 🚀 **Quick Test**

### 1. Make Sure Backend is Running

Check the logs - you should see:
```
INFO: ATLES-ECHO started successfully!
INFO: Application startup complete.
```

### 2. Add Some Test Knowledge

Run this script to populate the database:

```bash
cd d:\.atles\atles-echo
python test_add_knowledge.py
```

This will:
- ✅ Add 5 knowledge items about ATLES, Phoenix, SENTINEL, etc.
- ✅ Test semantic search
- ✅ Show system stats
- ✅ Verify everything works!

### 3. Test in Web UI

1. Go to http://localhost:3000/search
2. Try these searches:
   - `"embedding model"` - Should find ATLES Champion
   - `"consciousness research"` - Should find Phoenix
   - `"paper monitoring"` - Should find SENTINEL
   - `"what systems do I have?"` - Should find all systems!

### 4. Test File Watching

1. Create a new file: `d:\.atles\test.md`
2. Add some content:
   ```markdown
   # Test File
   This is a test to see if ECHO detects file changes!
   ```
3. Save it
4. Check Dashboard → Recent Events
5. Should see file creation event!

---

## 🔍 **Why "Nothing Found" Initially?**

The database starts **empty** (0 embeddings). You need to:

1. **Add knowledge manually** (using the test script)
2. **Let file watcher work** (create/edit files in `d:\.atles`)
3. **Use the API** (store knowledge via Python client)

Once you have some knowledge, semantic search will work!

---

## 📊 **Check System Health**

Visit http://localhost:3000 to see:
- Total embeddings
- Total knowledge items  
- System health
- Recent events

---

## 🎯 **Example: Adding Knowledge via Python**

```python
from core.echo_client import EchoClient

echo = EchoClient()

# Add knowledge
echo.store_knowledge(
    "Your important knowledge here",
    source_type="manual"
)

# Search for it
results = echo.search("your query", limit=5)

for result in results:
    print(f"{result['similarity']:.2f}: {result['content']}")
```

---

## ✅ **Expected Behavior**

After running `test_add_knowledge.py`:

**Dashboard:**
- Total Embeddings: 5
- Knowledge Items: 5
- All components: Healthy

**Search:**
- Query: "embedding model" → Finds ATLES Champion
- Query: "consciousness" → Finds Phoenix
- Query: "papers" → Finds SENTINEL

---

## 🐛 **Troubleshooting**

### Backend won't start
- Check for `asyncio` import error (should be fixed now!)
- Make sure you're in the right directory
- Check Python version: `python --version` (need 3.11+)

### "Nothing found" when searching
- Run `test_add_knowledge.py` first!
- Check stats: Are there any embeddings?
- Try lowering threshold: `threshold=0.3`

### File watching not working
- Check if file is in watched directory: `d:\.atles`
- Check file extension: `.py`, `.md`, `.txt`, etc.
- Look for file change events in logs

---

**Now go test it!** 🚀

