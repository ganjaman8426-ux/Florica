import 'package:flutter/material.dart';

import '../models/assignment.dart';
import '../services/api_client.dart';
import '../theme.dart';

class FloristScreen extends StatefulWidget {
  const FloristScreen({super.key, required this.api, required this.floristId});

  final ApiClient api;
  final String floristId;

  @override
  State<FloristScreen> createState() => _FloristScreenState();
}

class _FloristScreenState extends State<FloristScreen> {
  late Future<List<Assignment>> _assignments;

  @override
  void initState() {
    super.initState();
    _assignments = widget.api.fetchAssignments(widget.floristId);
  }

  Future<void> _refresh() async {
    setState(() {
      _assignments = widget.api.fetchAssignments(widget.floristId);
    });
  }

  Future<void> _transition(Assignment a, String to) async {
    try {
      await widget.api.transitionAssignment(a.id, to);
      await _refresh();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  Future<void> _submitQc(Assignment a) async {
    final urls = await showDialog<List<String>>(
      context: context,
      builder: (_) => const _QcDialog(),
    );
    if (urls == null || urls.isEmpty) return;
    try {
      await widget.api.submitQc(a.id, urls);
      await _refresh();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Заказы флориста')),
      body: FutureBuilder<List<Assignment>>(
        future: _assignments,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Ошибка: ${snapshot.error}'));
          }
          final items = snapshot.data ?? [];
          if (items.isEmpty) return const Center(child: Text('Нет назначенных заказов'));
          return ListView.separated(
            itemCount: items.length,
            separatorBuilder: (_, __) => const Divider(),
            itemBuilder: (context, i) => _AssignmentTile(
              assignment: items[i],
              onTransition: _transition,
              onSubmitQc: _submitQc,
            ),
          );
        },
      ),
    );
  }
}

class _AssignmentTile extends StatelessWidget {
  const _AssignmentTile({required this.assignment, required this.onTransition, required this.onSubmitQc});

  final Assignment assignment;
  final void Function(Assignment, String) onTransition;
  final void Function(Assignment) onSubmitQc;

  @override
  Widget build(BuildContext context) {
    return ListTile(
      title: Text('Заказ ${assignment.orderId}'),
      subtitle: Text('${assignment.segment} · статус: ${assignment.status}'),
      trailing: Wrap(
        spacing: 4,
        children: _actions(),
      ),
    );
  }

  List<Widget> _actions() {
    switch (assignment.status) {
      case 'NEW':
      case 'MATCHING':
        return [
          IconButton(icon: const Icon(Icons.check, color: sage), onPressed: () => onTransition(assignment, 'ACCEPTED')),
          IconButton(icon: const Icon(Icons.close, color: Colors.red), onPressed: () => onTransition(assignment, 'REJECTED')),
        ];
      case 'ACCEPTED':
        return [
          IconButton(icon: const Icon(Icons.play_arrow, color: sage), onPressed: () => onTransition(assignment, 'IN_PROGRESS')),
        ];
      case 'IN_PROGRESS':
        return [
          IconButton(icon: const Icon(Icons.photo_camera, color: sage), onPressed: () => onSubmitQc(assignment)),
        ];
      default:
        return [Text(assignment.qcStatus, style: const TextStyle(color: gold))];
    }
  }
}

class _QcDialog extends StatefulWidget {
  const _QcDialog();

  @override
  State<_QcDialog> createState() => _QcDialogState();
}

class _QcDialogState extends State<_QcDialog> {
  final _before = TextEditingController();
  final _after = TextEditingController();

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Фотоотчёт (QC)'),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          TextField(controller: _before, decoration: const InputDecoration(labelText: 'Фото ДО (URL)')),
          const SizedBox(height: 8),
          TextField(controller: _after, decoration: const InputDecoration(labelText: 'Фото ПОСЛЕ (URL)')),
        ],
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('Отмена')),
        ElevatedButton(
          onPressed: () => Navigator.pop(context, [_before.text, _after.text]),
          child: const Text('Отправить'),
        ),
      ],
    );
  }
}
