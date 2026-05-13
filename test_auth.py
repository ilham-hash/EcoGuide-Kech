#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json
import sys

api_url = 'http://localhost:5000'

print("🧪 Test API d'authentification...")
print("=" * 60)

# Test 1: Signup
print("\n1️⃣ Test SIGNUP")
data = {'email': 'arwa@test.com', 'password': 'test123456', 'nom': 'Arwa ElWai'}
try:
    response = requests.post(f'{api_url}/api/auth/signup', json=data, timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
except Exception as e:
    print(f"   ❌ Erreur: {e}")

# Test 2: Login
print("\n2️⃣ Test LOGIN")
data = {'email': 'arwa@test.com', 'password': 'test123456'}
try:
    response = requests.post(f'{api_url}/api/auth/login', json=data, timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
except Exception as e:
    print(f"   ❌ Erreur: {e}")

# Test 3: Duplicate email
print("\n3️⃣ Test SIGNUP avec email existant")
data = {'email': 'arwa@test.com', 'password': 'different', 'nom': 'Another'}
try:
    response = requests.post(f'{api_url}/api/auth/signup', json=data, timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    if "existe déjà" in str(response.json()):
        print("   ✅ Error handling works correctly!")
except Exception as e:
    print(f"   ❌ Erreur: {e}")

print("\n" + "=" * 60)
print("✅ Test terminé !")
