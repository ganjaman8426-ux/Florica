import 'package:flutter/material.dart';

import '../services/api_client.dart';
import '../theme.dart';
import 'catalog_screen.dart';
import 'coordinator_screen.dart';
import 'florist_screen.dart';

class AuthScreen extends StatefulWidget {
  const AuthScreen({super.key});

  @override
  State<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends State<AuthScreen> {
  final _api = ApiClient();
  final _email = TextEditingController();
  final _phone = TextEditingController();
  final _password = TextEditingController();
  final _fullName = TextEditingController();
  bool _isLogin = true;
  bool _busy = false;

  Future<void> _submit() async {
    setState(() => _busy = true);
    try {
      if (_isLogin) {
        await _api.login(_email.text, _password.text);
      } else {
        await _api.register(
          email: _email.text,
          phone: _phone.text,
          password: _password.text,
          fullName: _fullName.text,
        );
      }
      if (!mounted) return;
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(
          builder: (_) => _api.role == 'contractor'
              ? FloristScreen(api: _api, floristId: _email.text)
              : (_api.role == 'coordinator' || _api.role == 'admin')
                  ? CoordinatorScreen(api: _api)
              : CatalogScreen(api: _api),
        ),
      );
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 400),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Text('FLORiCa',
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 40, fontWeight: FontWeight.bold, color: sage)),
                const SizedBox(height: 8),
                Text(_isLogin ? 'Вход' : 'Регистрация',
                    textAlign: TextAlign.center, style: const TextStyle(color: charcoal)),
                const SizedBox(height: 24),
                TextField(controller: _email, decoration: const InputDecoration(labelText: 'Email')),
                if (!_isLogin) ...[
                  const SizedBox(height: 8),
                  TextField(controller: _fullName, decoration: const InputDecoration(labelText: 'Имя')),
                  const SizedBox(height: 8),
                  TextField(controller: _phone, decoration: const InputDecoration(labelText: 'Телефон')),
                ],
                const SizedBox(height: 8),
                TextField(controller: _password, obscureText: true, decoration: const InputDecoration(labelText: 'Пароль')),
                const SizedBox(height: 24),
                ElevatedButton(
                  onPressed: _busy ? null : _submit,
                  child: _busy ? const CircularProgressIndicator() : Text(_isLogin ? 'Войти' : 'Зарегистрироваться'),
                ),
                TextButton(
                  onPressed: () => setState(() => _isLogin = !_isLogin),
                  child: Text(_isLogin ? 'Нет аккаунта? Регистрация' : 'Есть аккаунт? Войти'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
