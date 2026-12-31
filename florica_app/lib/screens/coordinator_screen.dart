import 'package:flutter/material.dart';

import '../models/assignment.dart';
import '../models/florist.dart';
import '../models/order.dart';
import '../services/api_client.dart';
import '../theme.dart';

class CoordinatorScreen extends StatefulWidget {
  const CoordinatorScreen({super.key, required this.api});

  final ApiClient api;

  @override
  State<CoordinatorScreen> createState() => _CoordinatorScreenState();
}

class _CoordinatorScreenState extends State<CoordinatorScreen> {
  @override
  Widget build(BuildContext context) {
    return DefaultTabController(
      length: 3,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Панель координатора'),
          bottom: const TabBar(
            tabs: [
              Tab(text: 'Заказы'),
              Tab(text: 'Флористы'),
              Tab(text: 'Назначения'),
            ],
          ),
        ),
        body: TabBarView(
          children: [
            _OrdersTab(api: widget.api),
            _FloristsTab(api: widget.api),
            _AssignmentsTab(api: widget.api),
          ],
        ),
      ),
    );
  }
}

class _OrdersTab extends StatefulWidget {
  const _OrdersTab({required this.api});

  final ApiClient api;

  @override
  State<_OrdersTab> createState() => _OrdersTabState();
}

class _OrdersTabState extends State<_OrdersTab> {
  late Future<List<Order>> _orders;

  @override
  void initState() {
    super.initState();
    _orders = widget.api.fetchOrders();
  }

  Future<void> _assign(Order order) async {
    final florists = await widget.api.fetchFlorists();
    if (!mounted) return;
    final florist = await showDialog<Florist>(
      context: context,
      builder: (_) => SimpleDialog(
        title: Text('Назначить флориста на ${order.id}'),
        children: florists.map((f) {
          return SimpleDialogOption(
            onPressed: () => Navigator.pop(context, f),
            child: Text('${f.fullName} (${f.tier}, SLA ${f.slaRating})'),
          );
        }).toList(),
      ),
    );
    if (florist == null) return;
    try {
      await widget.api.createAssignment(orderId: order.id, floristId: florist.floristId, segment: 'B2C_RETAIL');
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Флорист ${florist.fullName} назначен на заказ')),
      );
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<Order>>(
      future: _orders,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Center(child: CircularProgressIndicator());
        }
        if (snapshot.hasError) {
          return Center(child: Text('Ошибка: ${snapshot.error}'));
        }
        final items = snapshot.data ?? [];
        return ListView.separated(
          itemCount: items.length,
          separatorBuilder: (_, __) => const Divider(),
          itemBuilder: (context, i) => ListTile(
            title: Text('Заказ ${items[i].id.substring(0, 8)}…'),
            subtitle: Text('${items[i].orderType} · ${items[i].status}'),
            trailing: TextButton(
              onPressed: () => _assign(items[i]),
              child: const Text('Назначить'),
            ),
          ),
        );
      },
    );
  }
}

class _FloristsTab extends StatefulWidget {
  const _FloristsTab({required this.api});

  final ApiClient api;

  @override
  State<_FloristsTab> createState() => _FloristsTabState();
}

class _FloristsTabState extends State<_FloristsTab> {
  late Future<List<Florist>> _florists;

  @override
  void initState() {
    super.initState();
    _florists = widget.api.fetchFlorists();
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<Florist>>(
      future: _florists,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Center(child: CircularProgressIndicator());
        }
        final items = snapshot.data ?? [];
        return ListView.separated(
          itemCount: items.length,
          separatorBuilder: (_, __) => const Divider(),
          itemBuilder: (context, i) => ListTile(
            leading: Icon(Icons.local_florist, color: items[i].verified ? sage : gold),
            title: Text(items[i].fullName),
            subtitle: Text('${items[i].tier} · SLA ${items[i].slaRating}'),
            trailing: Text(items[i].verified ? 'верифицирован' : 'не проверен',
                style: TextStyle(color: items[i].verified ? sage : gold, fontSize: 12)),
          ),
        );
      },
    );
  }
}

class _AssignmentsTab extends StatefulWidget {
  const _AssignmentsTab({required this.api});

  final ApiClient api;

  @override
  State<_AssignmentsTab> createState() => _AssignmentsTabState();
}

class _AssignmentsTabState extends State<_AssignmentsTab> {
  late Future<List<Assignment>> _assignments;

  @override
  void initState() {
    super.initState();
    _assignments = widget.api.fetchAllAssignments();
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<Assignment>>(
      future: _assignments,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Center(child: CircularProgressIndicator());
        }
        final items = snapshot.data ?? [];
        return ListView.separated(
          itemCount: items.length,
          separatorBuilder: (_, __) => const Divider(),
          itemBuilder: (context, i) => ListTile(
            title: Text('Заказ ${items[i].orderId}'),
            subtitle: Text('Флорист: ${items[i].floristId} · ${items[i].status}'),
          ),
        );
      },
    );
  }
}
