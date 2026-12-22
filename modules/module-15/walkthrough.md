# Module 15: Bulk File Processing

## Summary

Choose a processing strategy based on batch size and reliability needs. A single request suits a few files; iterative rereading may improve consistency but uses more tokens. Script-based processing can give each file a fresh context, reducing context drift and making repeatable large-scale work more consistent.

## Quiz

1. What causes context drift during large file batches?
   - Accumulated conversation history can dilute the original instructions.
2. Why use a script for repeatable bulk processing?
   - It can process files consistently in fresh contexts and scale to larger batches.
