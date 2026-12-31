import 'package:flutter/material.dart';

import '../models/shipment.dart';
import '../services/api_client.dart';
import '../theme.dart';

class TrackingScreen extends StatefulWidget {
  const TrackingScreen({super.key, required this.api});

  final ApiClient api;

  @override
  State<TrackingScreen> createState() => _TrackingScreenState();
}

class _TrackingScreenState extends State<TrackingScreen> {
  final _number = TextEditingController();
  Shipment? _shipment;
  String? _error;
  bool _busy = false;

  Future<void> _track() async {
    setState(() {
      _busy = true;
      _error = null;
      _shipment = null;
    });
    try {
      final s = await widget.api.trackShipment(_number.text.trim());
      setState(() => _shipment = s);
    } catch (e) {
      setState(() => _error = '$e');
    } finally {
      setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Трекинг доставки')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(controller: _number, decoration: const InputDecoration(labelText: 'Трек-номер (PM…)')),
            const SizedBox(height: 12),
            ElevatedButton(onPressed: _busy ? null : _track, child: const Text('Отследить')),
            const SizedBox(height: 24),
            if (_error != null) Text(_error!, style: const TextStyle(color: Colors.red)),
            if (_shipment != null)
              Card(
                child: ListTile(
                  leading: const Icon(Icons.local_shipping, color: sage),
                  title: Text(_shipment!.trackingNumber),
                  subtitle: Text(_shipment!.recipientName),
                  trailing: Text('Статус: ${_shipment!.status}',
                      style: const TextStyle(color: sage, fontWeight: FontWeight.w600)),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
