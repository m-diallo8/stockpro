import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/auth_service.dart';
import '../screens/pos_screen.dart';
import '../screens/product_list_screen.dart';
import '../screens/customer_list_screen.dart';
import '../screens/sale_history_screen.dart';
import '../screens/profile_screen.dart';

class SidebarDrawer extends StatelessWidget {
  const SidebarDrawer({super.key});

  @override
  Widget build(BuildContext context) {
    final authService = Provider.of<AuthService>(context);
    
    return Drawer(
      child: ListView(
        padding: EdgeInsets.zero,
        children: [
          DrawerHeader(
            decoration: BoxDecoration(
              color: Theme.of(context).primaryColor,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                const Icon(Icons.inventory_2, size: 40, color: Colors.white),
                const SizedBox(height: 8),
                const Text('STOCKPRO', style: TextStyle(color: Colors.white, fontSize: 20, fontWeight: FontWeight.bold)),
                Text(authService.user?.fullName ?? '', style: const TextStyle(color: Colors.white70)),
              ],
            ),
          ),
          
          _buildDrawerItem(context, Icons.dashboard, 'Tableau de bord', '/'),
          _buildDrawerItem(context, Icons.point_of_sale, 'Point de vente', '/pos'),
          _buildDrawerItem(context, Icons.inventory, 'Produits', '/products'),
          _buildDrawerItem(context, Icons.people, 'Clients', '/customers'),
          _buildDrawerItem(context, Icons.receipt_long, 'Ventes', '/sales'),
          
          const Divider(),
          _buildDrawerItem(context, Icons.person, 'Profil', '/profile'),
          _buildDrawerItem(context, Icons.logout, 'Déconnexion', '/logout', isLogout: true),
        ],
      ),
    );
  }

  Widget _buildDrawerItem(BuildContext context, IconData icon, String title, String route, {bool isLogout = false}) {
    return ListTile(
      leading: Icon(icon, color: isLogout ? Colors.red : null),
      title: Text(title, style: TextStyle(color: isLogout ? Colors.red : null)),
      onTap: () {
        Navigator.pop(context);
        if (isLogout) {
          Provider.of<AuthService>(context, listen: false).logout();
        } else {
          _navigateTo(context, route);
        }
      },
    );
  }

  void _navigateTo(BuildContext context, String route) {
    Widget screen;
    switch (route) {
      case '/pos':
        screen = const POSScreen();
        break;
      case '/products':
        screen = const ProductListScreen();
        break;
      case '/customers':
        screen = const CustomerListScreen();
        break;
      case '/sales':
        screen = const SaleHistoryScreen();
        break;
      case '/profile':
        screen = const ProfileScreen();
        break;
      default:
        return;
    }
    Navigator.push(context, MaterialPageRoute(builder: (_) => screen));
  }
}