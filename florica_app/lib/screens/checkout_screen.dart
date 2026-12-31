import 'package:flutter/material.dart';

import '../models/bouquet.dart';
import '../services/api_client.dart';
import '../theme.dart';

class CheckoutScreen extends StatefulWidget {
  const CheckoutScreen({super.key, required this.bouquet, required this.api});

  final Bouquet bouquet;
  final ApiClient api;

  @override
  State<CheckoutScreen> createState() => _CheckoutScreenState();
}

class _CheckoutScreenState extends State<CheckoutScreen> {
  final _name = TextEditingController();
  final _address = TextEditingController();
  bool _submitting = false;

  Future<void> _submit() async {
    setState(() => _submitting = true);
    try {
      await widget.api.createOrder(
        orderType: 'b2c_retail',
        totalAmountBani: widget.bouquet.priceBani,
        deliveryAddress: _address.text,
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Заказ создан! Предоплата на эскроу Florica.')),
      );
      Navigator.popUntil(context, (r) => r.isFirst);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Ошибка: $e')));
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Оформление заказа')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(widget.bouquet.name, style: const TextStyle(fontWeight: FontWeight.bold, color: charcoal)),
            Text('${widget.bouquet.priceMdl} MDL', style: const TextStyle(color: sage)),
            const SizedBox(height: 16),
            TextField(controller: _name, decoration: const InputDecoration(labelText: 'Имя')),
            const SizedBox(height: 8),
            TextField(controller: _address, decoration: const InputDecoration(labelText: 'Адрес доставки')),
            const SizedBox(height: 16),
            const Text('Оплата: предоплата на эскроу-счёт Florica (безопасная сделка).', style: TextStyle(fontSize: 12)),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _submitting ? null : _submit,
                child: _submitting ? const CircularProgressIndicator() : const Text('Подтвердить заказ'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
