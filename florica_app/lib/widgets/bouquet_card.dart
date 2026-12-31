import 'package:flutter/material.dart';

import '../models/bouquet.dart';
import '../theme.dart';

class BouquetCard extends StatelessWidget {
  const BouquetCard({super.key, required this.bouquet, this.onTap});

  final Bouquet bouquet;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: onTap,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              height: 140,
              color: sage.withValues(alpha: 0.2),
              child: bouquet.imageUrl.isNotEmpty
                  ? Image.network(bouquet.imageUrl, fit: BoxFit.cover)
                  : const Center(child: Icon(Icons.local_florist, color: sage, size: 48)),
            ),
            Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(bouquet.name, style: const TextStyle(fontWeight: FontWeight.bold, color: charcoal)),
                  const SizedBox(height: 4),
                  Text('${bouquet.priceMdl} MDL', style: const TextStyle(color: sage, fontWeight: FontWeight.w600)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
