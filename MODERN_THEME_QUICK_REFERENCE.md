# 🎨 Modern Theme - Quick Reference Guide

**Last Updated:** March 24, 2026  
**Version:** 1.0  
**Status:** Complete ✅

---

## 🚀 Quick Start

The modern-theme.css is already linked to ALL pages. No additional setup needed!

```html
<!-- Already included in all pages -->
<link rel="stylesheet" href="{{ url_for('static', filename='css/modern-theme.css') }}">
```

---

## 🎯 Commonly Used Classes

### **Buttons**

```html
<!-- Primary button (gradient) -->
<button class="btn btn-primary">Click Me</button>

<!-- Secondary button -->
<button class="btn btn-secondary">Secondary</button>

<!-- Danger button (red) -->
<button class="btn btn-danger">Delete</button>

<!-- Success button (green) -->
<button class="btn btn-success">Save</button>

<!-- Full-width button -->
<button class="btn btn-primary btn-block">Full Width</button>
```

### **Cards**

```html
<!-- Basic card -->
<div class="card">
  <div class="card-header">
    Card Title
  </div>
  <div class="card-body">
    Card content goes here
  </div>
</div>

<!-- Card with footer -->
<div class="card">
  <div class="card-header">Title</div>
  <div class="card-body">Body content</div>
  <div class="card-footer">Footer</div>
</div>
```

### **Forms**

```html
<!-- Form group with label -->
<div class="form-group">
  <label>Email Address</label>
  <input type="email" placeholder="Enter email" required>
  <p class="form-helper">We'll never share your email</p>
</div>

<!-- Form group with error -->
<div class="form-group">
  <label>Password</label>
  <input type="password" required>
  <p class="form-error">Password must be at least 8 characters</p>
</div>

<!-- Checkbox -->
<div class="checkbox-group">
  <input type="checkbox" id="agree">
  <label for="agree">I agree to terms</label>
</div>

<!-- Radio button -->
<div class="radio-group">
  <input type="radio" name="choice" id="opt1">
  <label for="opt1">Option 1</label>
</div>
```

### **Alerts**

```html
<!-- Success alert -->
<div class="alert alert-success">
  ✅ Operation completed successfully!
</div>

<!-- Danger alert -->
<div class="alert alert-danger">
  ❌ An error occurred. Please try again.
</div>

<!-- Warning alert -->
<div class="alert alert-warning">
  ⚠️ This action cannot be undone.
</div>

<!-- Info alert -->
<div class="alert alert-info">
  ℹ️ Please review carefully before proceeding.
</div>
```

### **Tables**

```html
<!-- Simple table -->
<table class="table">
  <thead>
    <tr>
      <th>Name</th>
      <th>Email</th>
      <th>Action</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>John</td>
      <td>john@example.com</td>
      <td><button class="btn btn-sm">Edit</button></td>
    </tr>
  </tbody>
</table>
```

---

## 📐 Layout Classes

### **Flexbox**

```html
<!-- Flex container -->
<div class="flex">
  <div>Item 1</div>
  <div>Item 2</div>
</div>

<!-- Center items -->
<div class="flex-center">
  <div>Centered content</div>
</div>

<!-- Space-between layout -->
<div class="flex-between">
  <div>Left</div>
  <div>Right</div>
</div>

<!-- Add gap/spacing -->
<div class="flex gap-md">
  <div>Item 1</div>
  <div>Item 2</div>
</div>
```

### **Grid**

```html
<!-- 2-column grid -->
<div class="grid grid-2 gap-lg">
  <div>Column 1</div>
  <div>Column 2</div>
</div>

<!-- 3-column grid -->
<div class="grid grid-3 gap-lg">
  <div>Column 1</div>
  <div>Column 2</div>
  <div>Column 3</div>
</div>

<!-- 4-column grid -->
<div class="grid grid-4 gap-md">
  <div>Col 1</div>
  <div>Col 2</div>
  <div>Col 3</div>
  <div>Col 4</div>
</div>
```

---

## 🎨 Color Classes

### **Text Colors**

```html
<!-- Primary color text -->
<p class="text-primary">Primary text</p>

<!-- Success color text -->
<p class="text-success">Success text</p>

<!-- Danger/red text -->
<p class="text-danger">Danger text</p>

<!-- Light gray text -->
<p class="text-muted">Muted text</p>
```

### **Background Colors**

```html
<!-- White background -->
<div class="bg-white">White background</div>

<!-- Light gray background -->
<div class="bg-light">Light background</div>

<!-- Primary color background -->
<div class="bg-primary">Primary background</div>
```

---

## 📏 Spacing Classes

### **Margin (Space Outside)**

```html
<!-- Margin small -->
<div class="m-sm">Small margin</div>

<!-- Margin medium -->
<div class="m-md">Medium margin</div>

<!-- Margin large -->
<div class="m-lg">Large margin</div>

<!-- Margin extra large -->
<div class="m-xl">XL margin</div>

<!-- Specific sides -->
<div class="m-lg">All sides</div>
<div class="mt-lg">Top only</div>
<div class="mb-lg">Bottom only</div>
<div class="ml-lg">Left only</div>
<div class="mr-lg">Right only</div>
```

### **Padding (Space Inside)**

```html
<!-- Padding small -->
<div class="p-sm">Small padding</div>

<!-- Padding medium -->
<div class="p-md">Medium padding</div>

<!-- Padding large -->
<div class="p-lg">Large padding</div>

<!-- Padding extra large -->
<div class="p-xl">XL padding</div>

<!-- Specific sides -->
<div class="pt-lg">Top only</div>
<div class="pb-lg">Bottom only</div>
<div class="pl-lg">Left only</div>
<div class="pr-lg">Right only</div>
```

---

## 🌑 Shadow Classes

```html
<!-- Light shadow -->
<div class="card shadow-sm">Light shadow</div>

<!-- Medium shadow -->
<div class="card shadow-md">Medium shadow</div>

<!-- Large shadow -->
<div class="card shadow-lg">Large shadow</div>

<!-- Extra large shadow -->
<div class="card shadow-xl">XL shadow</div>
```

---

## 🔄 Border & Rounded Corners

```html
<!-- Small rounded corners -->
<div class="rounded">Rounded</div>

<!-- Medium rounded corners -->
<div class="rounded-md">Rounded MD</div>

<!-- Large rounded corners -->
<div class="rounded-lg">Rounded LG</div>

<!-- Extra large rounded corners -->
<div class="rounded-xl">Rounded XL</div>
```

---

## 📱 Text Classes

### **Text Alignment**

```html
<!-- Center text -->
<p class="text-center">Centered text</p>

<!-- Right-align text -->
<p class="text-right">Right-aligned text</p>

<!-- Left-align text (default) -->
<p class="text-left">Left-aligned text</p>
```

### **Font Sizes**

```html
<!-- Small text (12px) -->
<p class="text-sm">Small text</p>

<!-- Base text (14px) -->
<p>Base text</p>

<!-- Large text (18px) -->
<p class="text-lg">Large text</p>

<!-- Extra large (24px) -->
<p class="text-xl">XL text</p>

<!-- 2XL (28px) -->
<p class="text-2xl">2XL text</p>

<!-- 3XL (32px) -->
<p class="text-3xl">3XL text</p>

<!-- 4XL (32px) -->
<p class="text-4xl">4XL text</p>
```

---

## 🎯 Complex Layouts

### **Hero Section**

```html
<div class="card shadow-xl rounded-lg overflow-hidden">
  <div class="card-header p-xxl">
    <h1 class="text-3xl">Welcome!</h1>
    <p class="text-muted">Your dashboard</p>
  </div>
  <div class="card-body p-lg">
    <p>Main content here</p>
  </div>
</div>
```

### **Product Card**

```html
<div class="card shadow-md">
  <img src="product.jpg" alt="Product" style="width: 100%;">
  <div class="card-body">
    <h3>Product Name</h3>
    <p class="text-muted">$99.99</p>
    <div class="flex gap-sm mt-md">
      <button class="btn btn-primary flex-grow">Add Cart</button>
      <button class="btn btn-secondary">Wishlist</button>
    </div>
  </div>
</div>
```

### **Two-Column Layout**

```html
<div class="grid grid-2 gap-lg">
  <div class="card">
    <div class="card-header">Sidebar</div>
    <div class="card-body">Navigation</div>
  </div>
  <div class="card">
    <div class="card-header">Main Content</div>
    <div class="card-body">Page content</div>
  </div>
</div>
```

### **Three-Column Dashboard**

```html
<div class="grid grid-3 gap-lg">
  <div class="card shadow-md">
    <div class="card-body p-lg">
      <h3 class="text-lg">Users</h3>
      <p class="text-2xl text-primary">1,234</p>
    </div>
  </div>
  <div class="card shadow-md">
    <div class="card-body p-lg">
      <h3 class="text-lg">Revenue</h3>
      <p class="text-2xl text-success">$50k</p>
    </div>
  </div>
  <div class="card shadow-md">
    <div class="card-body p-lg">
      <h3 class="text-lg">Orders</h3>
      <p class="text-2xl text-info">523</p>
    </div>
  </div>
</div>
```

---

## 🎨 Color Palette

### **Available Colors**

```
Primary:        #667eea (Purple-Blue)
Primary Dark:   #764ba2 (Dark Purple)
Primary Light:  #8b9ef5 (Light Blue)
Success:        #28a745 (Green)
Danger:         #dc3545 (Red)
Warning:        #ffc107 (Yellow)
Info:           #17a2b8 (Teal)

Neutrals:
White:          #ffffff
Light Gray:     #f5f5f5
Gray:           #ddd, #999
Dark Gray:      #666
Black:          #333
```

---

## 💡 Best Practices

### **DO ✅**
- Use CSS classes instead of inline styles
- Combine utility classes for quick layouts
- Use semantic HTML with proper structure
- Apply consistent spacing using theme scale
- Use color classes for visual hierarchy

### **DON'T ❌**
- Don't override theme colors with inline styles
- Don't use hard-coded pixel values
- Don't duplicate card/button markup
- Don't break responsive design with fixed widths
- Don't use outdated inline CSS

---

## 🔧 Common Patterns

### **Success Message**

```html
<div class="alert alert-success m-lg">
  <strong>✅ Success!</strong> Your changes have been saved.
</div>
```

### **Error Message**

```html
<div class="alert alert-danger m-lg">
  <strong>❌ Error!</strong> Please check the form and try again.
</div>
```

### **Loading State**

```html
<div class="flex-center gap-md">
  <div class="spinner"></div>
  <span>Loading...</span>
</div>
```

### **Empty State**

```html
<div class="card m-lg">
  <div class="card-body p-xxl text-center">
    <h3 class="text-lg">No items found</h3>
    <p class="text-muted">Try adjusting your filters</p>
  </div>
</div>
```

### **Modal-like Card**

```html
<div class="card shadow-xl rounded-lg m-lg" style="max-width: 600px; margin: 0 auto;">
  <div class="card-header p-lg flex-between">
    <h2>Dialog Title</h2>
    <button class="btn btn-secondary">✕</button>
  </div>
  <div class="card-body p-lg">
    Content here
  </div>
  <div class="card-footer p-lg flex-between gap-md">
    <button class="btn btn-secondary">Cancel</button>
    <button class="btn btn-primary">Confirm</button>
  </div>
</div>
```

---

## 📞 Support Reference

### **File Location**
```
/static/css/modern-theme.css (600+ lines)
```

### **Linked In All Pages**
```
Every template in /templates/user/ has modern-theme.css reference
```

### **Framework**
```
Utility-First CSS with CSS Variables
Works with any HTML structure
No JavaScript dependencies
```

---

## ✨ Summary

The modern-theme provides:
- ✅ 15+ component classes
- ✅ 20+ utility classes
- ✅ Responsive grid system
- ✅ Color system
- ✅ Typography scale
- ✅ Spacing system
- ✅ Shadow elevation
- ✅ Smooth animations

**All ready to use. No configuration needed!**

---

For full details, see: `UI_UPGRADE_COMPLETE.md`
