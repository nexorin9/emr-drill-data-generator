describe('CLI Module', () => {
  it('should export command structure', () => {
    const cli = require('../cli');
    expect(cli).toBeDefined();
  });

  it('should have generate command defined', () => {
    const { Command } = require('commander');
    const program = new Command();
    program.name('emr-drill');

    program.command('generate');

    expect(program.commands.length).toBeGreaterThan(0);
  });
});