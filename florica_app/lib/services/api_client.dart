import 'dart:convert';

import 'package:http/http.dart' as http;

import '../models/assignment.dart';
import '../models/bouquet.dart';
import '../models/florist.dart';
import '../models/order.dart';
import '../models/shipment.dart';

class ApiClient {
  ApiClient({
    this.baseUrl = 'https://florica.md/api/v1',
    this.shippingBaseUrl = 'https://florica.md/api/v1',
    this.floristBaseUrl = 'https://florica.md/api/v1',
  });

  final String baseUrl;
  final String shippingBaseUrl;
  final String floristBaseUrl;
  String? token;
  String? role;

  Map<String, String> get _headers => {
        'Content-Type': 'application/json',
        if (token != null) 'Authorization': 'Bearer $token',
      };

  Future<String> login(String email, String password) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/auth/login'),
      headers: _headers,
      body: jsonEncode({'email': email, 'password': password}),
    );
    if (resp.statusCode != 200) throw Exception('Неверный логин или пароль');
    final data = jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>;
    token = data['token'] as String;
    role = (data['role'] ?? 'client_b2c') as String;
    return token!;
  }

  Future<String> register({
    required String email,
    required String phone,
    required String password,
    required String fullName,
    String roleName = 'client_b2c',
  }) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/auth/register'),
      headers: _headers,
      body: jsonEncode({
        'email': email,
        'phone': phone,
        'password': password,
        'full_name': fullName,
        'role_name': roleName,
      }),
    );
    if (resp.statusCode != 200) throw Exception('Ошибка регистрации');
    final data = jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>;
    token = data['token'] as String;
    role = (data['role'] ?? roleName) as String;
    return token!;
  }

  Future<List<Bouquet>> fetchBouquets() async {
    final resp = await http.get(Uri.parse('$baseUrl/bouquets'), headers: _headers);
    if (resp.statusCode != 200) throw Exception('HTTP ${resp.statusCode}');
    final data = jsonDecode(utf8.decode(resp.bodyBytes)) as List<dynamic>;
    return data.map((e) => Bouquet.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<Order> createOrder({
    required String orderType,
    required int totalAmountBani,
    required String deliveryAddress,
  }) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/orders'),
      headers: _headers,
      body: jsonEncode({
        'order_type': orderType,
        'total_amount_bani': totalAmountBani,
        'delivery_address': deliveryAddress,
      }),
    );
    if (resp.statusCode != 200) throw Exception('HTTP ${resp.statusCode}');
    return Order.fromJson(jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>);
  }

  Future<List<Order>> fetchOrders() async {
    final resp = await http.get(Uri.parse('$baseUrl/orders'), headers: _headers);
    if (resp.statusCode != 200) throw Exception('HTTP ${resp.statusCode}');
    final data = jsonDecode(utf8.decode(resp.bodyBytes)) as List<dynamic>;
    return data.map((e) => Order.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<Shipment> trackShipment(String trackingNumber) async {
    final resp = await http.get(
      Uri.parse('$shippingBaseUrl/shipments/track/$trackingNumber'),
      headers: _headers,
    );
    if (resp.statusCode != 200) throw Exception('Отправление не найдено');
    return Shipment.fromJson(jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>);
  }

  Future<List<Assignment>> fetchAssignments(String floristId) async {
    final resp = await http.get(
      Uri.parse('$floristBaseUrl/assignments?florist_id=$floristId'),
      headers: _headers,
    );
    if (resp.statusCode != 200) throw Exception('HTTP ${resp.statusCode}');
    final data = jsonDecode(utf8.decode(resp.bodyBytes)) as List<dynamic>;
    return data.map((e) => Assignment.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<Assignment> transitionAssignment(int id, String toStatus) async {
    final resp = await http.post(
      Uri.parse('$floristBaseUrl/assignments/$id/transition'),
      headers: _headers,
      body: jsonEncode({'status': toStatus}),
    );
    if (resp.statusCode != 200) throw Exception('Переход невозможен');
    return Assignment.fromJson(jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>);
  }

  Future<Assignment> submitQc(int id, List<String> photoUrls) async {
    final resp = await http.post(
      Uri.parse('$floristBaseUrl/assignments/$id/qc'),
      headers: _headers,
      body: jsonEncode({'photo_urls': photoUrls}),
    );
    if (resp.statusCode != 200) throw Exception('Ошибка отправки отчёта');
    return Assignment.fromJson(jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>);
  }

  Future<List<Florist>> fetchFlorists() async {
    final resp = await http.get(Uri.parse('$floristBaseUrl/florists'), headers: _headers);
    if (resp.statusCode != 200) throw Exception('HTTP ${resp.statusCode}');
    final data = jsonDecode(utf8.decode(resp.bodyBytes)) as List<dynamic>;
    return data.map((e) => Florist.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<Assignment> createAssignment({
    required String orderId,
    required String floristId,
    required String segment,
  }) async {
    final resp = await http.post(
      Uri.parse('$floristBaseUrl/assignments'),
      headers: _headers,
      body: jsonEncode({'order_id': orderId, 'florist_id': floristId, 'segment': segment}),
    );
    if (resp.statusCode != 200) throw Exception('HTTP ${resp.statusCode}');
    return Assignment.fromJson(jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>);
  }

  Future<List<Assignment>> fetchAllAssignments() async {
    final resp = await http.get(Uri.parse('$floristBaseUrl/assignments'), headers: _headers);
    if (resp.statusCode != 200) throw Exception('HTTP ${resp.statusCode}');
    final data = jsonDecode(utf8.decode(resp.bodyBytes)) as List<dynamic>;
    return data.map((e) => Assignment.fromJson(e as Map<String, dynamic>)).toList();
  }
}
