import 'package:url_launcher/url_launcher.dart';

enum CoreLaunchMode { browser, customTab, truenasConnect }

class CoreApp {
  const CoreApp({
    required this.name,
    required this.description,
    required this.url,
    required this.icon,
    required this.capabilities,
    this.launchMode = CoreLaunchMode.customTab,
    this.ownerOnly = false,
  });

  final String name;
  final String description;
  final String url;
  final String icon;
  final List<String> capabilities;
  final CoreLaunchMode launchMode;
  final bool ownerOnly;

  Future<void> launch() async {
    final uri = Uri.parse(url);
    if (!await launchUrl(uri, mode: LaunchMode.externalApplication)) {
      throw StateError('Unable to open $name.');
    }
  }
}

/// Temporary governed catalog seed. The production API will replace this with
/// the registry plus live Authentik authorization, fail-closed.
const coreApps = <CoreApp>[
  CoreApp(name: 'Files', description: 'Private file service', url: 'https://files.midwest24.com', icon: 'assets/branding/midwest24-files-icon.png', capabilities: ['Files', 'Upload', 'Share']),
  CoreApp(name: 'Records', description: 'Private records service', url: 'https://records.midwest24.com', icon: 'assets/branding/midwest24-core-records-icon.png', capabilities: ['Records', 'Search', 'Access control']),
  CoreApp(name: 'Automation', description: 'Workflow automation', url: 'https://automation.midwest24.com', icon: 'assets/branding/midwest24-core-automation-icon.png', capabilities: ['Workflows', 'Triggers', 'Runs']),
  CoreApp(name: 'Coaching', description: 'Practice, assignments, and progress', url: 'https://coaching.midwest24.com', icon: 'assets/branding/midwest24-core-coaching-icon.png', capabilities: ['Practice', 'Assignments', 'Progress']),
  CoreApp(name: 'Curriculum', description: 'Learner-visible coaching curriculum', url: 'https://curriculum.midwest24.com', icon: 'assets/branding/midwest24-core-curriculum-icon.png', capabilities: ['Lessons', 'Offline reading', 'Search']),
  CoreApp(name: 'Cameras', description: 'Private camera service', url: 'https://cameras.midwest24.com', icon: 'assets/branding/midwest24-core-cameras-icon.png', capabilities: ['Cameras', 'Live view', 'Recordings']),
  CoreApp(name: 'Code', description: 'Source code and repositories', url: 'https://code.midwest24.com', icon: 'assets/branding/midwest24-core-code-icon.png', capabilities: ['Repositories', 'Issues', 'Actions']),
  CoreApp(name: 'Convert', description: 'Document and media conversion', url: 'https://convert.midwest24.com', icon: 'assets/branding/midwest24-core-convert-icon.png', capabilities: ['Convert', 'Export', 'Files']),
  CoreApp(name: 'Dashboard', description: 'Midwest24 service dashboard', url: 'https://dashboard.midwest24.com', icon: 'assets/branding/midwest24-core-dashboard-icon.png', capabilities: ['Status', 'Services', 'Metrics']),
  CoreApp(name: 'Documents', description: 'Private document service', url: 'https://documents.midwest24.com', icon: 'assets/branding/midwest24-core-documents-icon.png', capabilities: ['Documents', 'Search', 'Share']),
  CoreApp(name: 'Drive', description: 'Private files and shared documents', url: 'https://drive.midwest24.com', icon: 'assets/branding/midwest24-core-drive-icon.png', capabilities: ['Recent files', 'Upload', 'Share']),
  CoreApp(name: 'Enterprise', description: 'MIDWESTGuard enterprise workspace', url: 'https://enterprise.midwest24.com/enterprise-poc/control/jobs', icon: 'assets/branding/midwest24-core-enterprise-icon.png', capabilities: ['Business tools', 'Records', 'Workflows']),
  CoreApp(name: 'Institute', description: 'Midwest24 learning institute', url: 'https://institute.midwest24.com', icon: 'assets/branding/midwest24-core-institute-icon.png', capabilities: ['Learning', 'Courses', 'Resources']),
  CoreApp(name: 'Photos', description: 'Private photos and albums', url: 'https://photos.midwest24.com', icon: 'assets/branding/midwest24-core-photos-icon.png', capabilities: ['Albums', 'Upload', 'Search']),
  CoreApp(name: 'Board', description: 'Tasks and assigned work', url: 'https://board.midwest24.com', icon: 'assets/branding/midwest24-core-board-icon.png', capabilities: ['Assigned work', 'Due dates', 'Status']),
  CoreApp(name: 'Diagrams', description: 'Editable system and app diagrams', url: 'https://diagrams.midwest24.com/library/', icon: 'assets/branding/midwest24-core-diagrams-icon.png', capabilities: ['Create', 'Search', 'Version history']),
  CoreApp(name: 'Notes', description: 'Private shared notes', url: 'https://notes.midwest24.com', icon: 'assets/branding/midwest24-core-documents-icon.png', capabilities: ['Recent notes', 'Search', 'Share']),
  CoreApp(name: 'Manual', description: 'Midwest24 operating manual', url: 'https://manual.midwest24.com', icon: 'assets/branding/midwest24-core-manual-icon.png', capabilities: ['Search', 'Procedures', 'Recovery']),
  CoreApp(name: 'Sign', description: 'Document signing service', url: 'https://sign.midwest24.com', icon: 'assets/branding/midwest24-core-sign-icon.png', capabilities: ['Sign', 'Requests', 'Documents']),
  CoreApp(name: 'Vault', description: 'Private secrets and credentials', url: 'https://vault.midwest24.com', icon: 'assets/branding/midwest24-core-vault-icon.png', capabilities: ['Credentials', 'Secure sharing', 'Access control'], ownerOnly: true),
  CoreApp(name: 'Workspace', description: 'Midwest24 internal workspace', url: 'https://workspace.midwest24.com', icon: 'assets/branding/midwest24-core-workspace-icon.png', capabilities: ['Workspace', 'Files', 'Collaboration']),
  CoreApp(name: 'Midwest24 Core Admin', description: 'Phone-reliable Midwest24 administration', url: 'https://web.truenasconnect.net/', icon: 'assets/branding/midwest24-core-systems-icon.png', capabilities: ['Health', 'Apps', 'Storage'], launchMode: CoreLaunchMode.truenasConnect, ownerOnly: true),
  CoreApp(name: 'Midwest24 Core VPN', description: 'Secure Midwest24 network access', url: 'https://vpn.midwest24.com/', icon: 'assets/branding/midwest24-core-vpn-icon.png', capabilities: ['Tailnet status', 'Device access', 'Network security'], ownerOnly: true),
];
